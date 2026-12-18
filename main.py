"""CLI runner. Resume interrupted conversations with Command(resume=...)."""
import argparse, json
from langgraph.types import Command
from agent.graph import app

def main():
    p=argparse.ArgumentParser(description="Talent Market Scout CLI"); p.add_argument("--input",help="JSON hiring request file"); p.add_argument("--thread-id",default="talent-market-scout-cli"); args=p.parse_args()
    request=json.load(open(args.input,encoding="utf-8")) if args.input else json.loads(input("Hiring request JSON: "))
    cfg={"configurable":{"thread_id":args.thread_id}}
    result=app.invoke({"original_request":request,"clarification_answers":{},"clarification_attempts":0,"retry_count":0,"max_retries":2,"minimum_results":20,"raw_jobs":[],"assumptions":[],"limitations":[],"errors":[]},config=cfg)
    while "__interrupt__" in result:
        payload=result["__interrupt__"][0].value
        print("Clarification needed:")
        for q in payload.get("questions",[]): print("-",q)
        print("Provide answers as JSON. Example: {\"role\":\"Software Engineer\",\"location\":\"Austin, Texas\",\"seniority\":\"Mid-level\"}")
        answers=json.loads(input("Answers: "))
        result=app.invoke(Command(resume=answers),config=cfg)
    if result.get("json_output"):
        print(result["markdown_output"])
        with open("market_brief.json","w",encoding="utf-8") as f: f.write(result["json_output"])
        with open("market_brief.md","w",encoding="utf-8") as f: f.write(result["markdown_output"])
    else: print("Run did not complete:",result.get("errors",[]))

if __name__=="__main__": main()

