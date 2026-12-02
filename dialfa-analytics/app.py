"""
Dialfa Business Intelligence Dashboard
Main Flask Application
"""

from flask import Flask, render_template, jsonify, request, send_file, session
import os
from datetime import datetime
import logging
import traceback
from flask_babel import Babel, _, get_locale
from flask_login import LoginManager, login_required, current_user
from config import Config

# Import cache configuration
from cache_config import init_cache, cache

# Import our custom modules
from database.connection import DatabaseManager
from analytics.financial import FinancialAnalytics
from analytics.inventory import InventoryAnalytics
from analytics.sales import SalesAnalytics
from analytics.purchase import PurchaseAnalytics

# Import authentication
from auth.models import get_user_by_id, admin_problem

# Import routes
from routes.dashboard import dashboard_bp
from routes.financial import financial_bp
from routes.inventory import inventory_bp
from routes.sales import sales_bp
from routes.purchase import purchase_bp
from routes.retool_compat import retool_bp
from routes.cache_admin import cache_admin_bp
from routes.mcp import mcp_bp
from auth.routes import auth_bp
from database.readonly import consulta_solo_lectura

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Configuration
    app.config['DEBUG'] = True
    app.config.from_object(Config)
    if Config.SECRET_KEY_PROBLEM:
        app.logger.warning("SECRET_KEY is not set and the random key could not be shared between the workers (%s): "
                           "each worker signs sessions with its own key, so logins fail from one request to the "
                           "next. Set SECRET_KEY.", Config.SECRET_KEY_PROBLEM)
    elif not Config.SECRET_KEY_FROM_ENV:
        app.logger.warning("SECRET_KEY is not set: sessions are signed with a random key that lasts as long as "
                           "this container, so every deploy logs everyone out. Set SECRET_KEY.")
    
    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'
    
    admin_problem_now = admin_problem()
    if admin_problem_now:
        app.logger.warning(f"Sin usuario admin: {admin_problem_now}. El login va a rechazar a todos.")

    @login_manager.user_loader
    def load_user(user_id):
        """Load user by ID for Flask-Login"""
        return get_user_by_id(user_id)
    
    # Initialize cache
    init_cache(app)
    app.logger.info("Cache system initialized")
    
    # Initialize Babel for internationalization
    babel = Babel()
    
    def get_locale():
        # 1. Check if language is set in session
        if 'language' in session:
            lang = session['language']
            app.logger.info(f"Language from session: {lang}")
            return lang
        # 2. Check if language is in URL parameters
        if request.args.get('lang'):
            session['language'] = request.args.get('lang')
            app.logger.info(f"Language from URL: {session['language']}")
            return session['language']
        # 3. Use browser's preferred language
        default_lang = request.accept_languages.best_match(app.config['LANGUAGES'].keys()) or app.config['BABEL_DEFAULT_LOCALE']
        app.logger.info(f"Language from browser/default: {default_lang}")
        return default_lang
    
    babel.init_app(app, locale_selector=get_locale)
    
    # Make get_locale and translation functions available in templates
    @app.context_processor
    def inject_conf_vars():
        return {
            'get_locale': get_locale,
            'LANGUAGES': app.config['LANGUAGES']
        }
    
    # Make Babel functions available in Jinja2 templates
    app.jinja_env.globals.update(_=_, ngettext=lambda s, p, n: s if n == 1 else p)
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Initialize database manager
    try:
        db_manager = DatabaseManager()
        app.logger.info("Database manager initialized successfully")
    except Exception as e:
        app.logger.error(f"Failed to initialize database manager: {e}")
        raise
    
    # Initialize analytics modules
    try:
        financial_analytics = FinancialAnalytics(db_manager)
        inventory_analytics = InventoryAnalytics(db_manager)
        sales_analytics = SalesAnalytics(db_manager)
        purchase_analytics = PurchaseAnalytics(db_manager)
        app.logger.info("Analytics modules initialized successfully")
    except Exception as e:
        app.logger.error(f"Failed to initialize analytics modules: {e}")
        raise
    
    # Store in app context for access in routes
    app.db_manager = db_manager
    app.financial_analytics = financial_analytics
    app.inventory_analytics = inventory_analytics
    app.sales_analytics = sales_analytics
    app.purchase_analytics = purchase_analytics
    # MCP and the collections dashboard: read-only connection to the sales base, xERP status for `calidad`
    app.consulta_ro = consulta_solo_lectura(Config.SPISA_PG_URL)
    app.xerp_estado = db_manager.xerp_estado
    
    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(cache_admin_bp)  # Cache admin routes
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(financial_bp, url_prefix='/financial')
    app.register_blueprint(inventory_bp, url_prefix='/inventory')
    app.register_blueprint(sales_bp, url_prefix='/sales')
    app.register_blueprint(purchase_bp, url_prefix='/purchase')
    app.register_blueprint(retool_bp)
    app.register_blueprint(mcp_bp)  # POST /mcp: bearer token (DIALFA_MCP_TOKENS), outside flask-login
    
    @app.route('/')
    @login_required
    def index():
        """Main dashboard page"""
        try:
            return render_template('dashboard.html')
        except Exception as e:
            app.logger.error(f"Error rendering dashboard: {e}")
            return render_template('error.html', error=str(e)), 500
    
    def _estado(probe, if_failed):
        try:
            return probe()
        except Exception as e:
            app.logger.warning(f"Health probe {getattr(probe, '__name__', probe)} failed: {type(e).__name__}")
            return if_failed

    @app.route('/api/health')
    def health_check():
        """Railway's deploy healthcheck: always 200 while the app answers. The databases are reported as they are
        and never turn into a failed deploy (a down xERP must not block one).
        database: SPISA Postgres "connected" | "disconnected" | "not configured" (real SELECT 1)
        xerp: "ok" | "no responde" | "no configurado"
        version: the commit this container was built from (Railway sets RAILWAY_GIT_COMMIT_SHA on a deploy from
                 GitHub), or "unknown". It is what tells a deploy that landed from the previous build still serving.
        """
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'database': _estado(db_manager.postgres_estado, 'disconnected'),
            'xerp': _estado(db_manager.xerp_estado, 'no responde'),
            'version': os.environ.get('RAILWAY_GIT_COMMIT_SHA') or 'unknown'
        })
    
    @app.route('/api/system-info')
    def system_info():
        """Get system information"""
        try:
            # Test both databases
            spisa_status = db_manager.test_connection()
            
            # Get basic table counts
            customer_count = db_manager.execute_scalar("SELECT COUNT(*) FROM Customers", 'SPISA')
            transaction_count = db_manager.execute_scalar("SELECT COUNT(*) FROM Transactions", 'SPISA')
            
            return jsonify({
                'databases': {
                    'SPISA': 'connected' if spisa_status else 'disconnected',
                    'xERP': 'available'
                },
                'data_summary': {
                    'customers': customer_count or 0,
                    'transactions': transaction_count or 0
                },
                'last_updated': datetime.now().isoformat()
            })
        except Exception as e:
            app.logger.error(f"System info error: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/favicon.ico')
    def favicon():
        """Serve favicon"""
        return '', 204  # No content
    
    @app.route('/set_language/<language>')
    def set_language(language=None):
        """Set the language preference"""
        if language in app.config['LANGUAGES']:
            session['language'] = language
            app.logger.info(f"Language set to: {language}")
        return jsonify({'status': 'success', 'language': session.get('language', 'es')})
    
    @app.route('/clear_session')
    def clear_session():
        """Clear session (for debugging)"""
        session.clear()
        app.logger.info("Session cleared")
        return jsonify({'status': 'success', 'message': 'Session cleared'})
    
    @app.route('/api/my-ip')
    def get_my_ip():
        """Get the outbound IP address of this Railway deployment"""
        import requests as req
        try:
            # Try multiple IP detection services
            ip_services = [
                'https://api.ipify.org?format=json',
                'https://ifconfig.me/ip',
                'https://icanhazip.com'
            ]
            
            detected_ips = []
            for service in ip_services:
                try:
                    response = req.get(service, timeout=5)
                    if 'json' in service:
                        ip = response.json()['ip']
                    else:
                        ip = response.text.strip()
                    detected_ips.append({'service': service, 'ip': ip})
                except Exception as e:
                    detected_ips.append({'service': service, 'error': str(e)})
            
            # Get the most common IP
            ips = [item['ip'] for item in detected_ips if 'ip' in item]
            primary_ip = ips[0] if ips else 'Unable to detect'
            
            return jsonify({
                'primary_ip': primary_ip,
                'all_detections': detected_ips,
                'x_forwarded_for': request.headers.get('X-Forwarded-For', 'Not set'),
                'x_real_ip': request.headers.get('X-Real-IP', 'Not set'),
                'remote_addr': request.remote_addr,
                'instructions': {
                    'azure_firewall': {
                        'rule_name': 'Railway-Production',
                        'start_ip': primary_ip,
                        'end_ip': primary_ip
                    }
                }
            })
        except Exception as e:
            return jsonify({
                'error': str(e),
                'remote_addr': request.remote_addr,
                'headers': dict(request.headers)
            }), 500
    
    @app.errorhandler(403)
    def forbidden(error):
        return render_template('error.html', 
                             error="You do not have permission to access this resource", 
                             error_code=403), 403
    
    @app.errorhandler(404)
    def not_found(error):
        return render_template('error.html', 
                             error="Page not found", 
                             error_code=404), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f"Internal server error: {error}")
        return render_template('error.html', 
                             error="Internal server error", 
                             error_code=500), 500
    
    @app.errorhandler(Exception)
    def handle_exception(e):
        """Handle uncaught exceptions"""
        app.logger.error(f"Unhandled exception: {e}")
        app.logger.error(traceback.format_exc())
        return render_template('error.html', 
                             error="An unexpected error occurred", 
                             error_code=500), 500
    
    # Add template filters
    @app.template_filter('currency')
    def currency_filter(amount):
        """Format currency in templates"""
        if amount is None:
            return "$0"
        if amount >= 1000000:
            return f"${amount/1000000:.1f}M"
        elif amount >= 1000:
            return f"${amount/1000:.1f}K"
        else:
            return f"${amount:,.2f}"
    
    @app.template_filter('percentage')
    def percentage_filter(value):
        """Format percentage in templates"""
        if value is None:
            return "0%"
        return f"{value:.1f}%"
    
    return app

if __name__ == '__main__':
    try:
        app = create_app()
        app.logger.info("Starting Dialfa Analytics Dashboard...")
        # Local only, debug only when asked: the Werkzeug debugger runs any code its page is sent, so on
        # 0.0.0.0 it was code execution for anyone on the network. DIALFA_HOST=0.0.0.0 to share it on purpose.
        app.run(host=os.environ.get('DIALFA_HOST', '127.0.0.1'), port=5000,
                debug=os.environ.get('FLASK_DEBUG', 'false').lower() == 'true')
    except Exception as e:
        print(f"Failed to start application: {e}")
        traceback.print_exc()
