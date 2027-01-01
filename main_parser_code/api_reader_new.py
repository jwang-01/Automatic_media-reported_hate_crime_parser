
import openai
import json
import pandas as pd
import time
import os
import requests

def news_analyzer3(main_log, clean_data, big_evidence):
    compared_summary = clean_data["Summary of Crime"]
    compared_date = clean_data["Date of Act of Hate"]
    compared_victim = clean_data["Name (Victim)"]
    compared_perpetrator = clean_data["Name (Perpetrator)"]
    
    evidence = []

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
                {"role": "system", "content": f"Determine if the hate crime provided is the same hate crime as the details of the following event: '{summary}', '{date_of_act}', 'Name (Perpetrator)': '{perpetrator}', 'Name (Victim)': '{victim}'. If one of the details are missing, indicate which then compare the remaining sections. "
                "Compare two crime/incident summaries to decide if they report on the same underlying real-world hate crime "
                "(including follow-up reports, court updates, or articles with partial details). "
                "Treat them as the same hate crime if they refer to the same incident/plot/attack "
                "at the same location around the same time period, even if one article gives a suspect's, victim's, or anyone else involved's name or age "
                "and the other does not, or if one adds later developments like charges or court dates or discusses similar events that are not the main, underlying hate crime discussed in the article "
                "Only return false when they clearly describe distinct incidents as in different location, far away times, different people involved, different plots/attacks/incident"
                "List any missing comparison fields in 'Missing sections' and explain your reasoning."},
                {
                "role": "user",
                "content": f"{compared_summary}, {compared_date}, {compared_victim}, {compared_perpetrator}"}
            ],
            "temperature": 0.2,
            "top_p": 0.90,
            "frequency_penalty": 0.2,
            "max_tokens":5000,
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

            clean_data1 = None
            
            for attempt in range(3):
                try:
                    response = requests.post(invoke_url, headers=headers, json=payload, timeout=60)
                    response.raise_for_status()
                    result = response.json()
                    raw_content = result["choices"][0]["message"]["content"]
                    clean_data1 = json.loads(raw_content)
                    break
                except requests.exceptions.RequestException as e:
                    print(f"Row {s} attempt {attempt + 1}/3 failed (network/server): {e}")
                    time.sleep(2 ** attempt)  # waits 1s, 2s, 4s
                except json.JSONDecodeError as e:
                    print(f"Row {s} attempt {attempt + 1}/3 failed (JSONDecodeError): {e.pos}")
                    break
            if clean_data1 is None:
                print(f"Skipping cluster comparison {s}")
                if s == len(main_log) - 1:
                    main_log[f"{len(main_log)}"] = [clean_data]
                continue

            print(f"Done processing")
            evidence.append({
                "comparison verdict": clean_data1,
                "compared summary": summary,
            })

            if clean_data1["Same event?"] == True:
                main_log[f"{s}"].append(clean_data)
                print(clean_data1)
                break
            elif s == (len(main_log)-1):
                print(clean_data1)
                main_log[f"{len(main_log)}"] = [clean_data]
                break
            else:
                continue 
    
    big_evidence[compared_summary] = evidence
    new_data = pd.DataFrame.from_dict(main_log, orient="index")
    print(new_data.head())

    new_data.to_json("tagged_articles.json", orient="records", lines=True, date_format="iso") #turn into json file to use later
    
    with open("tagged_articles.json", "w", encoding="utf-8") as f:
        json.dump(main_log, f, indent=4, default=str)
    
    
    with open("ID_evidence.json", "w", encoding="utf-8") as f:
        json.dump(big_evidence, f, indent=4)
        print("Completed evidence")

    return "tagged_articles.json", "ID_evidence.json"

def news_analyzer2(text_parsed, main_log, big_evidence):
    df = pd.read_json(text_parsed, lines=True) #get article text
    df = df.fillna("Not Known")

    big_list = []
    
    for s in range(len(df)):
        text = df.at[s, "Text"]
        url = df.at[s, "URL"]
        publish_date = df.at[s, "Publication Date"]
        invoke_url = "https://integrate.api.nvidia.com/v1/chat/completions"
        stream = False

        KEY = os.environ.get("NVIDIA_API_KEY")

        headers = {
            "Authorization": f"Bearer {KEY}",
            "Accept": "text/event-stream" if stream else "application/json",
        }
        print("Processing...")
        payload = {
        "model": "nvidia/nemotron-3.5-lightning-30b-a3b",
        "messages": [
            {"role": "system", "content": ("from article, Determine if its a hate crime (criminal offense motivated by racial bias) and give reason for your answer "
            "race and name of victim and perpetrator (add evidence indicating to race/reason of hate) "
            "the personality and hobbies and goals of the victim (what their aspirations were) written so that it is completely anonymized and "
            "cannot be linked back to a specific individual through a web search or 'jigsaw identification' (no location attached, no names, no age can be listed, only the general activity)m"
            "provide evidence from article and reasoning for the personality, hobbies, and goals "
            "then summary of what led up to with quotes from the article supporting this summary, happened, and resulted from event " 
            "Find the location of the crime, including country. Determine if location is not located in the United States of America. If location is located in the United States of America, state the location. "
            "and date only no reasoning of when the act of hate occured and the arrest date and when the crime was officially classified as a hate crime "
            "and any other relevant dates. Add date reasoning after. "
            "If no info available for 1 of previous sections, report none for that section only. ")},
            {
            "role": "user",
            "content": f"Published: {publish_date}. Body:{text}"}
        ],
        "temperature": 0.2,
        "top_p": 0.9,
        "frequency_penalty":0.2,
        "max_tokens": 5000,
        "seed": 42,
        "stream": stream,
        "response_format": {"type":"json_schema",
                    "json_schema": {
                        "name": "Article_Analysis",
                        "strict": True,
                        "schema": {
                            "type": "object",
                            "properties": {
                                "Publication Date": {"type": "string"},
                                "Hate Crime?" : {"type":"boolean"},
                                "Reasoning" : {"type":"string"},
                                "Race (Victim) + Anonymized Personality, Hobbies, Goals": {"type": "string"},
                                "Name (Victim)": {"type": "string"},
                                "Quote from article supporting Personality, Hobbies, Goals": {"type": "string"},
                                "Race (Perpetrator)": {"type": "string"},
                                "Name (Perpetrator)": {"type": "string"},
                                "Reasoning with quotes (Perpetrator Race)": {"type": "string"},
                                "Summary of Crime": {
                                    "type": "string"
                                },
                                "Summary supporting reasoning and quotes":{"type": "string"},
                                "In the United States of America?" : {"type": "boolean"},
                                "Location of Crime": {
                                    "type": "string"
                                },
                                "Date of Act of Hate": {"type": "string"},
                                "Reasoning for Date of Act of Hate": {"type": "string"},
                                "Date of Arrest" : {"type": "string"},
                                "Reasoning for Date of Arrest": {"type": "string"},
                                "Date of Classification": {"type": "string"},
                                "Reasoning for Date of Classification": {"type": "string"},
                                "Additional dates + context": {"type": "array", "items": {"type": "string"}}
                            },
                            "required": ["Publication Date", "Hate Crime?", "Reasoning", "Race (Victim) + Anonymized Personality, Hobbies, Goals", "Name (Victim)","Name (Perpetrator)","Quote from article supporting Personality, Hobbies, Goals", "Race (Perpetrator)", "Reasoning with quotes (Perpetrator Race)", "Summary of Crime", "Summary supporting reasoning and quotes", "In the United States of America?", "Date of Act of Hate", "Reasoning for Date of Act of Hate", "Date of Arrest", "Reasoning for Date of Arrest", "Date of Classification", "Reasoning for Date of Classification", "Additional dates + context",
                                            "Location of Crime"],
                            "additionalProperties": False
                        }
                    }
        },
        "chat_template_kwargs": {
            "enable_thinking": False
        }
        }

        clean_data = None

        for attempt in range(3):
            try:
                response = requests.post(invoke_url, headers=headers, json=payload, timeout=60)
                response.raise_for_status()
                result = response.json()
                raw_content = result["choices"][0]["message"]["content"]
                clean_data = json.loads(raw_content)
                break
            except requests.exceptions.RequestException as e:
                print(f"Row {s} attempt {attempt + 1}/3 failed (network/server): {e}")
                time.sleep(2 ** attempt)  # waits 1s, 2s, 4s
            except json.JSONDecodeError as e:
                print(f"Row {s} attempt {attempt + 1}/3 failed (JSONDecodeError): {e.pos}")
                break
        if clean_data is None:
            print(f"Skipping row {s} ({url})")
            continue

        clean_data["URL"] = url
        clean_data["Publication Date"] = publish_date
        big_list.append(clean_data)
        print(f"{s} Done processing")

        if (clean_data["Hate Crime?"] is not True):
            continue
        elif clean_data["In the United States of America?"] is not True:
            continue
        else:
            news_analyzer3(main_log, clean_data, big_evidence)


    df = pd.DataFrame(big_list)

    return big_list, "tagged_articles.json", "ID_evidence.json"