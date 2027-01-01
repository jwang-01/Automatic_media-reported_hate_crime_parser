import requests
import os
import json

invoke_url = "https://integrate.api.nvidia.com/v1/chat/completions"
stream = False

KEY = os.environ.get("NVIDIA_API_KEY")

headers = {
    "Authorization": f"Bearer {KEY}",
    "Accept": "text/event-stream" if stream else "application/json",
}

payload = {
  "model": "nvidia/nemotron-3.5-lightning-30b-a3b",
  "messages": [
    {"role": "system", "content": "from article, Determine if its a hate crime (criminal offense motivated by racial bias) and give reason for your answer, race of victim and perpetrator (add evidence to support your assumption or evidence indicating to race/reason of hate), the personality and hobbies and goals of the victim (what their aspirations were) given with quotes from the article that support the answer with written so that it is completely anonymized and cannot be linked back to a specific individual through a web search or 'jigsaw identification', then summary of what led up to, happened, and resulted from event, location of the act of violence, and date of when the act of hate occured and trial date and any other relevant dates. If no info available for 1 of previous sections, report none for that section only. If not hate crime, report none for all."},
    {
      "role": "user",
      "content": "WASHINGTON, Oct 15: India's ambassador to the US Vinay Mohan Kwatra on Thursday termed the attempted mass shooting at a Hindu temple near Chicago as \"deeply disturbing\" and said racist violence has no place in a civilised society.\n\nKwatra's remarks came a day after a teenager was arrested for allegedly plotting to carry out a \"mass shooting\" at a Hindu temple in the US state of Illinois.\n\n\"The attempted mass shooting at the Hindu temple in Aurora is deeply disturbing. Racist violence including anti-Hindu and anti-India hate has no place in a civilized society,\" Kwatra said in a post on X.\n\nAdvertisement\n\nThe US Assistant Attorney General Harmeet Dhillon said the Civil Rights Division of the Department of Justice will investigate the incident.\n\n\"Concerning. @CivilRights will review\/investigate,\" Dhillon said in a post on X.\n\nSeveral Indian diaspora groups have condemned the attempted mass shooting at a Hindu temple in Aurora, Illinois.\n\n\"This incident is a stark reminder that anti-India and anti-Hindu hatred is not merely online and political rhetoric -- it can translate into real world threats against our community and places of worship,\" Foundation for India and Indian Diaspora Studies (FIIDS) said.\n\nCoalition of Hindus of North America (CoHNA) appealed to authorities to protect temples.\n\n\"We urge elected officials and law enforcement agencies to take the growing threats against Hindu places of worship seriously, strengthen protections, and unequivocally condemn Hinduphobia,\" the organisation said.\n\n\"We also call on temples and community organisations to review their security measures, remain vigilant, and promptly report suspicious activity,\" it added.\n\n\"There's also no question that the hate has gone from inchoate to a very coherent anti-Hindu animus that is now radicalising white supremacists online. The risk of online hate spilling into real world violence has never been higher,\" said Suhag Shukla, Executive Director, Hindu American Foundation.\n\nEarlier this month, the Swaminarayan Hindu Temple Vadthaldham in greater Cleveland, Ohio, was vandalised by unidentified persons.\n\nIn 2025, a Hindu temple in Spanish Fork, Utah faced gunfire. Four temples in California and three in New York have been vandalised with hate slogans.\n\nThe Hanuman statue in Sugarland, Texas, has been facing regular calls to knock it down, CoHNA said. (PTI)"
    }
  ],
  "temperature": 1,
  "top_p": 0.95,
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
                          "Hate Crime?" : {"type":"boolean"},
                          "Reasoning" : {"type":"string"},
                          "Race (Victim) + Reasoning": {"type": "string"},
                          "Victim background + textual evidence":{"type":"string"},
                          "Race (Perpetrator) + Reasoning": {"type": "string"},
                          "Summary of Crime": {
                              "type": "string"
                          },
                          "Location of Crime": {
                              "type": "string"
                          },
                          "Date of Act of Hate": {"type": "string"},
                          "Date of Trial": {"type": "string"},
                          "Additional dates + context": {"type": "array", "items": {"type": "string"}}
                      },
                      "required": ["Hate Crime?", "Reasoning", "Race (Victim) + Reasoning", "Victim background + textual evidence", "Race (Perpetrator) + Reasoning", "Summary of Crime", "Date of Act of Hate","Date of Trial","Additional dates + context",
                                    "Location of Crime"],
                      "additionalProperties": False
                  }
              }
  },
  "chat_template_kwargs": {
    "enable_thinking": False
  },
  "skip_special_tokens": False
}

response = requests.post(invoke_url, headers=headers, json=payload)

result = response.json()

raw_content = result["choices"][0]["message"]["content"]
clean_data = json.loads(raw_content)

print(json.dumps(clean_data, indent=2))

with open("result.json", "w") as f:
    json.dump(clean_data, f, indent=2)
