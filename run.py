from project import create_app

if __name__ == '__main__':
    app = create_app(
        user="library",
        password="library",
        database="library",
        host="localhost",
        secret_key="SecretKey123"
    )

    app.run(debug=False) # set to false on release
