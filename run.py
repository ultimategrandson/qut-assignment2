from project import create_app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True) # set to false on release
