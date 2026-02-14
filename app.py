from flask import Flask, render_template, request, jsonify
app = Flask(__name__)
from PIL import Image
import base64
import google.generativeai as genai
from io import BytesIO
import time
import httpx
from dotenv import load_dotenv
import os
load_dotenv()



print(os.getenv("API_KEY"))
genai.configure(api_key= os.getenv('API_KEY'))

model = genai.GenerativeModel("gemini-2.5-flash")

arrayofactions= [{'kindofaction' : 'navigate', 'navigatto' : 'about', 'path' : '/about'}, {'kindofaction' : 'navigate', 'navigatto' : 'login', 'path' : '/login'}, {'kindofaction' : 'navigate', 'navigatto' : 'dashboard', 'path' : '/dashboard'}, {'kindofaction' :'formfilling', 'navigatto' : 'form', 'path' : '/formfillingbyAI'}]
userdata = {
    'username' : 'rehan',
    'age' : '18',
    'contactnumber' : 9529766334
}
@app.route("/")
def hello_world():

    return render_template("homepage.html")

@app.route("/chatbot", methods=['POST', 'GET'])
def botresponse() :
    print("here")
    jsondata = request.get_json()
    print("got the jsondata")
    prompt = jsondata.get('message')
    print(f"got the prompt : {prompt}")

    developerprompt = f"Hey gemini, take this user prompt  {prompt} and analyze it and decide if the user is asking for image generation or asking to perform tasks like if the user wants to navigate to the specific page, etc.. and return 1 if the image generation is the case or return 2 if performing action or navigation is a task and return 0 if it is not. do not return anything else or extra words.."
    botprediction = model.generate_content(developerprompt)
    print(f"prediction of bot : {botprediction.text}")

    if botprediction.text == "1" :

        print("calling API")
        responsefromcolab = httpx.post("https://uneconomically-dorsiventral-leta.ngrok-free.dev/image_generation",json={'message' : prompt}, timeout=5000)
        print("request sent")
        jsonresponse = responsefromcolab.json()
        print(f"response :\n{jsonresponse}")
        
        imagedata = jsonresponse.get('response')
        
        img_bytes = base64.b64decode(imagedata)   # text → bytes
        buffer = BytesIO(img_bytes)
        buffer.seek(0)   # always rewind before reading
        image = Image.open(buffer)
        image.save("./static/generated.png")
        print("image saved")
        time.sleep(5)
        return jsonify({
            'msg' : 'success',
            'img' : True,
            'botmessage' : 'Got and shown the image'
        })
    elif botprediction.text == "2" :
        developerprompt2 = f"""
You are a strict command parser.

You are given:
1) A user input
2) A list of allowed actions with their corresponding kind and path

Your task:
- Determine whether the user intends to NAVIGATE or PERFORM an ACTION that EXACTLY MATCHES one of the provided actions.
- If a match exists, return ONLY the matched action's:
  kind,path
-also return 1 if the action is navigation and 2 if the action is formfilling 

Rules (MANDATORY):
- Output ONLY in this exact format: yourresponse regarding the action performed, kind,path
- Do NOT add explanations, words, punctuation, or formatting
- Do NOT invent new actions
- Do NOT modify the provided data
- If no action matches, return exactly: none
- Matching must be semantic (e.g., "go to dashboard" → dashboard)

Allowed actions:
{arrayofactions}

User input:
\"\"\"{prompt}\"\"\"
"""
        
        botprediction2 = model.generate_content(developerprompt2) 
        print(botprediction2)
        arrayofdata = botprediction2.text.split(",")
        if(arrayofdata[0] == "1") :
            return jsonify({
            'msg' : 'success',
        'types' : 'action',
        'kind': arrayofdata[1],
        'path' : arrayofdata[2],
        'botmessage' : 'performing your action...'
        }
        )
        elif arrayofdata[0] == "2" :
            return jsonify({
                'msg' : 'success',
                'types' : 'action',
                'kind' : arrayofdata[1],
                'path' : arrayofdata[2],
                'botmessage' : 'filling form wait...'
            })

    else :
        print("sending the gemini response")
        modelresponse = model.generate_content(prompt)
        print("Got bot response")
        return jsonify({
            'msg' : 'success',
        'types' : 'text',
      "botmessage" : modelresponse.text.replace("*", " ").replace("#", " ")
    })
@app.route("/formfillingbyAI")
def form_filling() : 
    #Passing static data for now, In future integrating the database and dynamically sending the data to the forfillingbyai.html page 
    return render_template("formfillingbyai.html", userdatatobepassed= userdata)
@app.route("/about")
def aboutpage() : 
    return "<h1>About me</h1>"

@app.route("/dashboard")
def dashboard():
    return "<h1>dashboard page</h1>"
if __name__ == "__main__":
    app.run(debug=True)
