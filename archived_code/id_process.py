from groq import Groq
import json
import pandas as pd
import time
import os
import requests

def news_analyzer3(main_log, clean_data):
    compared_summary = clean_data["Summary of Crime"]
    compared_date = clean_data["Date of Act of Hate"]
    compared_victim = clean_data["Name (Victim)"]
    compared_perpetrator = clean_data["Name (Perpetrator)"]
    
    if len(main_log) == 0:
        main_log["0"] = [clean_data]

    else:
        for s in range(len(main_log)):
            s = int(s)
            summary = main_log[f"{s}"][0]["Summary of Crime"] 
            date_of_act = main_log[f"{s}"][0]["Date of Act of Hate"]
            perpetrator = main_log[f"{s}"][0]["Name (Perpetrator)"]
            victim = main_log[f"{s}"][0]["Name (Victim)"]

            invoke_url = "https://integrate.api.nvidia.com/v1/chat/completions"
            stream = False

            KEY = os.environ.get("NVIDIA_API_KEY")

            #start comparing - want to find the same event as it and code w/ the same tag

            headers = {
                "Authorization": f"Bearer {KEY}",
                "Accept": "text/event-stream" if stream else "application/json",
            }
            print("Processing...")
            payload = {
            "model": "nvidia/nemotron-3.5-lightning-30b-a3b",
            "messages": [
                {"role": "system", "content": f"Determine if the case/event provided is the same hate crime as the details of the following event: '{summary}', '{date_of_act}', 'Name (Perpetrator)': '{perpetrator}', 'Name (Victim)': '{victim}'. If one of the details are missing, indicate which then compare the remaining sections. Respond with 'Yes' if it is the same hate crime, 'No' if it is not and provide reasoning and quotes for the decision. Beware that one article might specify the names and the other may not."},
                {
                "role": "user",
                "content": f"{compared_summary}, {compared_date}, {compared_victim}, {compared_perpetrator}"}
            ],
            "temperature": 1,
            "top_p": 0.95,
            "max_tokens":10000,
            "seed": 42,
            "stream": stream,
            "response_format": {"type":"json_schema",
                        "json_schema": {
                            "name": "Article_Analysis",
                            "strict": True,
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "Same event?": {"type": "boolean"},
                                    "Reasoning": {"type": "string"},
                                    "Missing sections": {"type": "array", "items": {"type": "string"}}
                                },
                                "required": ["Same event?", "Reasoning", "Missing sections"],
                                "additionalProperties": False
                            }
                        }
            },
            "chat_template_kwargs": {
                "enable_thinking": False
            }
            }


            response = requests.post(invoke_url, headers=headers, json=payload)

            result = response.json()

            raw_content = result["choices"][0]["message"]["content"]
            clean_data1 = json.loads(raw_content)
            print(f"Done processing")

            if clean_data1["Same event?"] == True:
                main_log[f"{s}"].append(clean_data1)
                break
            elif s == (len(main_log)-1):
                main_log[f"{len(main_log)}"] = [clean_data1]
                break
            else:
                continue 

    new_data = pd.DataFrame.from_dict(main_log, orient="index")
    print(new_data.head())

    new_data.to_json("tagged_articles.json", orient="records", lines=True, date_format="iso") #turn into json file to use later

    return "tagged_articles.json"

