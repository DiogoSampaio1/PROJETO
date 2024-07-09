# Durin - Backend

## Requirements

1. Install python3-full python3-dev python3-venv default-libmysqlclient-dev build-essential pkg-config


> sudo apt install python3-full  python3-dev python3-venv default-libmysqlclient-dev build-essential pkg-config

2. Deploy the test database at the file db.sql

> more info at https://dev.mysql.com/doc/

3. Set up a python virtual enviroment on backend

    > python3 -m venv venv 

    > source venv/bin/activate 

    > pip3 install -r requirements.txt 
 
    If you want to update the packages do so at your own risk and when you find a stable version freeze the versions and save them in a requirements.txt file
    More info at https://pip.pypa.io/en/stable/cli/pip/

   Remember to change the engine connection according to your database name, user name and password on the backend

5. Run the backend

    > flask --app server.py --debug run

    The server should run on http://127.0.0.1:5000
    Testing api on http://127.0.0.1:5000/apidocs/ is powered by flassger and can be used for testing


# Frontend 
 - we are using veutify for the frontend, it's simple after understanding the template view ideology of any vue-like framework
 > you can find more information at https://vuetifyjs.com/en/, I recommend familiarizing yourself wiht components as well as vue-router https://router.vuejs.org/guide/
# Requirements 
 - requires node, it can be installed whichever way but i recommend node version manager, also known as nvm, available at https://github.com/nvm-sh/nvm
 > the version used was v20.11.1 , change at your own risk


 - leverages axios at https://axios-http.com/docs/intro for http requests to the backend

 - on the frontend folder you will need to execute the following commands
    
    > npm i
    
 - this will install the npm dependencies
    > npm run dev
 - will start the frontend 
    
