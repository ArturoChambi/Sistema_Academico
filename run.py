import os
from app import create_app

# Render usará 'production', localmente usará 'development'
app = create_app(os.environ.get('FLASK_ENV', 'development'))

if __name__ == '__main__':
    # Esto solo se ejecuta si corres 'python run.py' en local
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)