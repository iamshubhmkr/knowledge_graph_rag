import boto3
from langchain_aws import ChatBedrock
from src.config import settings
from src.logger import setup_logger

logger = setup_logger(__name__)

def get_llm():
    try:
        client = boto3.client(
            "bedrock-runtime",
            region_name=settings.AWS_DEFAULT_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        )
        return ChatBedrock(client=client, model_id=settings.MODEL_ID, model_kwargs={"temperature": 0, "max_tokens": 4096})
    except Exception as e:
        logger.critical(f"Failed to initialize Bedrock Client: {e}")
        raise e