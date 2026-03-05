#!/usr/bin/env python3

from flask import Flask, request
from flask_migrate import Migrate
from models import db, Restaurant, Pizza, RestaurantPizza

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.environ.get(
    "DB_URI", f"sqlite:///{os.path.join(BASE_DIR, 'app.db')}"
)

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.json.compact = False

db.init_app(app)
migrate = Migrate(app, db)


@app.route("/")
def index():
    return "<h1>Code challenge</h1>"


# --------------------- Restaurants ---------------------

@app.route("/restaurants")
def get_restaurants():
    restaurants = Restaurant.query.all()
    return [r.to_dict() for r in restaurants], 200


@app.route("/restaurants/<int:id>")
def get_restaurant(id):
    restaurant = db.session.get(Restaurant, id)
    if not restaurant:
        return {"error": "Restaurant not found"}, 404

    return {
        "id": restaurant.id,
        "name": restaurant.name,
        "address": restaurant.address,
        "restaurant_pizzas": [
            {
                "id": rp.id,
                "price": rp.price,
                "pizza_id": rp.pizza_id,
                "restaurant_id": rp.restaurant_id,
                "pizza": {
                    "id": rp.pizza.id,
                    "name": rp.pizza.name,
                    "ingredients": rp.pizza.ingredients
                }
            }
            for rp in restaurant.restaurant_pizzas
        ]
    }, 200


@app.route("/restaurants/<int:id>", methods=["DELETE"])
def delete_restaurant(id):
    restaurant = db.session.get(Restaurant, id)
    if not restaurant:
        return {"error": "Restaurant not found"}, 404

    db.session.delete(restaurant)
    db.session.commit()
    return "", 204


# --------------------- Pizzas ---------------------

@app.route("/pizzas")
def get_pizzas():
    pizzas = Pizza.query.all()
    return [p.to_dict() for p in pizzas], 200


# --------------------- RestaurantPizza ---------------------

@app.route("/restaurant_pizzas", methods=["POST"])
def create_restaurant_pizza():
    data = request.get_json()
    if not data:
        return {"errors": ["Invalid JSON"]}, 400

    try:
        price = data["price"]
        pizza_id = data["pizza_id"]
        restaurant_id = data["restaurant_id"]

        restaurant = db.session.get(Restaurant, restaurant_id)
        pizza = db.session.get(Pizza, pizza_id)

        if not restaurant or not pizza:
            return {"errors": ["Invalid pizza_id or restaurant_id"]}, 400

        rp = RestaurantPizza(price=price, pizza_id=pizza_id, restaurant_id=restaurant_id)
        db.session.add(rp)
        db.session.commit()

        return {
            "id": rp.id,
            "price": rp.price,
            "pizza_id": rp.pizza_id,
            "restaurant_id": rp.restaurant_id,
            "pizza": {
                "id": pizza.id,
                "name": pizza.name,
                "ingredients": pizza.ingredients
            },
            "restaurant": {
                "id": restaurant.id,
                "name": restaurant.name,
                "address": restaurant.address
            }
        }, 201

    except Exception:
        db.session.rollback()
        return {"errors": ["validation errors"]}, 400


if __name__ == "__main__":
    app.run(port=5555, debug=True)