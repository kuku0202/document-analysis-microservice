from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
	app_name: str = "Document Analysis Service"
	env: str = Field(default="dev")
	log_level: str = Field(default="INFO")

	ocr_enable: bool = Field(default=True)
	layout_detectron2_enable: bool = Field(default=False)
	nlp_enable: bool = Field(default=True)
	metrics_enable: bool = Field(default=True)

	max_pages_per_request: int = Field(default=50)
	max_concurrent_pages: int = Field(default=4)

	hf_model_summarization: str = Field(default="sshleifer/distilbart-cnn-12-6")
	hf_model_ner: str = Field(default="dslim/bert-base-NER")

	tesseract_cmd: str | None = None

	class Config:
		env_file = ".env"
		extra = "ignore"


settings = Settings()


