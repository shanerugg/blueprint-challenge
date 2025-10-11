Hello!

I just want to say that this week was incredibly busy for me, so I apologize for submitting the challenge in this
half-finished state. Regardless, I will tell you how to run and test out the API calls that I have setup with
very very basic encryption (just flipping the string).

First, you must enter the python virtual environment using the following command in the terminal (cmd, not powershell)
.venv\Scripts\activate.bat

Next, we must navigate to the main python file (cd server/src)

And finally, in order to start local hosting using the uvicorn package, we use the following command:
uvicorn main:app --reload

If all goes well, the website should now be locally hosted.
We now are able to make three API calls:

POST encrypt (with the following body)
{
"key": "string"
"data": "string"
}
Response:
{
"data": "string"
}

POST decrypt (with the following body)
{
"key": "string"
"data": "string"
}

Response:
{
"data": "string"
}

GET logs (with the following query parameters)
(link)/api/v1/logs?size=10&offset=0
--^ --^ - size (int): Must be 1-100, default 10. Displays that number of logs when the get request is made - offset (int): Specifies how many logs are skipped from the beginning, default 0.

And that's all I had time for. Thank you!!!
