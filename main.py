from flask import Flask
from flasgger import Swagger
from di.container import Container

app = Flask(__name__)

swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": 'apispec',
            "route": '/apispec.json',
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/api/docs"
}

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Tic-Tac-Toe API",
        "description": "REST API для игры в крестики-нолики с алгоритмом Minimax",
        "version": "1.0.0",
        "contact": {
            "name": "provemet"
        }
    },
    "host": "127.0.0.1:5000",
    "basePath": "/",
    "schemes": ["http"],
    "tags": [
        {
            "name": "Game",
            "description": "Операции с игрой в крестики-нолики"
        }
    ]
}

swagger = Swagger(app, config=swagger_config, template=swagger_template)

container = Container()
container.wire(modules=['web.route.game', 'web.route.auth', 'web.route.game_management', 'web.route.user', 'web.auth.basic_auth'])

from web.route import bp as game_bp, cp as main_bp, auth_bp, game_management_bp, user_bp
#create_game_bp, 

app.register_blueprint(game_bp)
app.register_blueprint(main_bp)
# app.register_blueprint(create_game_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(game_management_bp)
app.register_blueprint(user_bp)

if __name__ == '__main__':
    import logging
    logging.basicConfig(level=logging.DEBUG)
    app.run(host='0.0.0.0', port=5000, debug=True)
