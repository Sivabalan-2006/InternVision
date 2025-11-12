from flask import Flask, request, jsonify, Response
from flask_graphql import GraphQLView
from schema import schema
from auth import token_required

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"message": "GraphQL API is running. Visit /graphql endpoint at /playground"})

# GraphQL endpoint
@app.route("/graphql", methods=["POST"])
@token_required
def graphql_server():
    data = request.get_json()
    query = data.get("query")
    variables = data.get("variables")
    result = schema.execute(query, variable_values=variables)

    response = {}
    if result.errors:
        response["errors"] = [str(error) for error in result.errors]
    if result.data:
        response["data"] = result.data

    return jsonify(response)


# Playground route
@app.route("/playground", methods=["GET"])
def playground():
    html = '''
    <!DOCTYPE html>
    <html>
      <head>
        <meta charset=utf-8/>
        <title>GraphQL Playground</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <link rel="stylesheet"
          href="https://cdn.jsdelivr.net/npm/graphql-playground-react/build/static/css/index.css"
        />
        <link rel="shortcut icon"
          href="https://cdn.jsdelivr.net/npm/graphql-playground-react/build/favicon.png"
        />
        <script src="https://cdn.jsdelivr.net/npm/graphql-playground-react/build/static/js/middleware.js"></script>
      </head>
      <body>
        <div id="root">
          <style>
            body {
              background-color: rgb(23, 42, 58);
              font-family: Open Sans, sans-serif;
              height: 90vh;
            }
            #root {
              height: 100vh;
              width: 100vw;
            }
          </style>
          <script>
            window.addEventListener('load', function (event) {
              GraphQLPlayground.init(document.getElementById('root'), {
                endpoint: '/graphql'
              })
            })
          </script>
        </div>
      </body>
    </html>
    '''
    return Response(html, mimetype='text/html')


if __name__ == "__main__":
    app.run(debug=True)
