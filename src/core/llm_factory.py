import boto3
from langchain_aws import ChatBedrock
from src.config import settings

def get_llm():
    """Returns the AWS Bedrock Claude 3.5 Sonnet client."""
    client = boto3.client(
        "bedrock-runtime",
        region_name=settings.AWS_DEFAULT_REGION,
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
    )
    
    return ChatBedrock(
        client=client,
        model_id=settings.MODEL_ID,
        model_kwargs={"temperature": 0, "max_tokens": 4096}
    )