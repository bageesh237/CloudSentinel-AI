import json
def handler(event, context):
    print(json.dumps({"component":"cloudsentinel-processor","event":event}, default=str))
    return {"statusCode":200,"body":"accepted"}
