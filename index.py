# import os
# from flask import Flask, request, jsonify, render_template
# from flask_cors import CORS 

# from schema import get_recommendation_dict
# from rcmd import Recommendation
# from middleware.auth_token import token_required
      


# app = Flask(__name__)
# CORS(app)   
# frontend_url = os.getenv('FRONTEND_END_URL')
# CORS(app, resources={
#     r"/recommended": {"origins": [frontend_url, "https://blog-frontend-teal-ten.vercel.app", "http://localhost:5173"]}
# })

# @app.route("/")
# @token_required
# def home():
#     return render_template('index.html')    


# @app.route('/recommended',methods=['POST'])
# @token_required
# def recommended_people():
#     # data = request.json
#      # email = data.get('email')

#     user_data = request.user #from token
#     email = user_data.get("email")
    
#     people_network = Recommendation(connectons=get_recommendation_dict())

#     recommend_people = people_network.neighbour(user = email)
    

#     return jsonify({'recommended_people':recommend_people})

# if __name__=='__main__':
#     app.run(debug=False)

import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

from schema import get_recommendation_dict
from rcmd import Recommendation
from enrich import enrich_recommendations
from middleware.auth_token import token_required


app = Flask(__name__)
CORS(app)
frontend_url = os.getenv('FRONTEND_END_URL')
CORS(app, resources={
    r"/recommended": {"origins": [frontend_url, "https://blog-frontend-teal-ten.vercel.app", "http://localhost:5173"]}
})


@app.route("/")
@token_required
def home():
    return render_template('index.html')


@app.route('/recommended', methods=['POST'])
@token_required
def recommended_people():
    user_data = request.user
    email = user_data.get("email")
    tenant_id = user_data.get("tenantId")   # now required — see note below

    if not tenant_id:
        return jsonify({"message": "tenantId missing from token"}), 400

    people_network = Recommendation(connectons=get_recommendation_dict(tenant_id))
    recommended_emails = people_network.neighbour(user=email)
    print(f"email: {email}, tenantId:{tenant_id}")

    enriched = enrich_recommendations(email, tenant_id, recommended_emails)

    return jsonify({'recommended_people': enriched})


if __name__ == '__main__':
    app.run(debug=True)