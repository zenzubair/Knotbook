from flask import Blueprint, jsonify
import stripe

payments_rt = Blueprint("payments_rt", __name__)

stripe.api_key = "pk_test_51SXv"

@payments_rt.route('/create_checkout_session', methods=['POST'])
def create_checkout_session():
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {'name': 'Event Booking Demo'},
                    'unit_amount': 5000,
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url="http://localhost:5000/success",
            cancel_url="http://localhost:5000/cancel",
        )
        return jsonify({'id': session.id})
    except Exception as e:
        return jsonify(error=str(e)), 403
