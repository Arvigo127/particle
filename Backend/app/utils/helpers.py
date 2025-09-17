# generic utility functions

def model_name_conversion(model : str, green_mode : bool):
    """
    Convert model names from Frontend format (either ChatGPT, DeepSeek, or WatsonX), to the actual name used by LiteLLM. Also considers green mode to user lighter weight models
    """
    if green_mode:
        match model:
            case "ChatGPT":
                return "openai/gpt-3.5-turbo"
            case "DeepSeek":
                return "deepseek/deepseek-chat"
            case "WatsonX":
                return "watsonx/ibm/granite-13b-chat-v2"
    else:
        match model:
            case "ChatGPT":
                return "openai/gpt-4o-mini"
            case "DeepSeek":
                return "deepseek/deepseek-chat"
            case "WatsonX":
                return "watsonx/ibm/granite-13b-chat-v2"
