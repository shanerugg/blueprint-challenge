Hello!

I just want to say that this week was incredibly busy for me, so I apologize for submitting the challenge in this
purely backend state. Regardless, I have set up working key generation and proper RSA encryption and decryption,
as well as database logging using a postgre database (inside docker), and thus the API part of this developer
challenge is mostly finished. Here's how to use it:

The first thing you need to do is create & start a postgres database inside of docker.
Make sure you have the desktop app installed and open.

- Open cmd (as admin) and navigate to this project folder.
- Run: docker compose up -d
- This should make a new container called blueprint-challenge.
- Start the container up by clicking the play button next to it in the desktop app.

Next, we will install the packages. If you would like to create a virtual environment to house the packages, to do so:
Open your IDE and navigate to the terminal.

- py -3 -m venv (name) <-- usually I just make it venv for name
- To enter the venv: venv\Scripts\activate.bat

To install the required packages:

- pip install -r requirements.txt

Finally, we start up our API with the following:

- uvicorn main:app --reload

And that's it! You can now interface with the API by making calls with the following syntax.

- I recommend using postman or some other software, it makes it much easier.

<--------------->

POST generate-keys (http://127.0.0.1:8000/api/v1/generate-keys)

Body:

{

}

(Leave body empty)

Response:

{

"public_key": "string" <-- Your public key

"private_key": "string" <-- Your private key

}

<--------------->

POST encrypt (http://127.0.0.1:8000/api/v1/encrypt)

Body:

{

"key": "string" <-- THIS SHOULD BE YOUR PUBLIC KEY INCLUDING THE NEWLINE CHARACTERS!!!!

"data": "string" <-- The message you want to encode

}

Response:
{

"data": "string" <-- Your encoded string

}

<--------------->

POST decrypt (http://127.0.0.1:8000/api/v1/decrypt)

{

"key": "string" <-- THIS SHOULD BE YOUR PRIVATE KEY INCLUDING THE NEWLINE CHARACTERS!!!!

"data": "string" <-- The encrypted message generated from the encrypt post call.

}

Response:

{

"data": "string"

}

<--------------->

GET logs (http://127.0.0.1:8000/api/v1/logs)

At the end of the link add:

- ?size=(#1-100)&offset=(#0-100)

So an example link will look like

http://127.0.0.1:8000/api/v1/logs?size=10&offset=2

size = The amount of logs that will be displayed from one GET call

offset = The amount of logs that will be skipped in the display (1 skips the earliest call, 2 the 2 earliest, etc)

<--------------->

Thank you!! :D
