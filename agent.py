#from llm import parse_intent
from capabilities import CAPABILITIES
from dependency_manager import ensure_libraries

from ollama import parse_intent,classify_capability

from safety import validate
from executor import execute

def prepare_environment(user_input):
    print(user_input)
    classification = classify_capability(user_input)
    capability = classification["capability"]

    if capability not in CAPABILITIES:
        raise Exception("Unsupported capability")

    libs = CAPABILITIES[capability]["libraries"]

    print(f"This action requires: {libs}")
    confirm = input("Install missing libraries? (yes/no): ")

    if confirm.lower() != "yes":
        raise Exception("User denied installation")

    ensure_libraries(libs)
    return capability


def handle_message(user_input, auto_confirm=False):
    intent = parse_intent(user_input)
    # validate(intent)

    capability = prepare_environment(user_input)

    if capability == "aws":
        from aws_executor import list_ec2_instances
        return list_ec2_instances()

    if capability == "kubernetes":

        if intent["action"] == "scale_deployment" and not auto_confirm:
            return {
                "intent": intent,
                "message": "CONFIRM_REQUIRED"
            }

        result = execute(intent)

    return {
        "intent": intent,
        "result": result
    }
    