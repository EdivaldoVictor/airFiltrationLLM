"""LangChain integration service with Ollama Phi model."""
import logging
import time
from typing import Optional
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from tenacity import retry, stop_after_attempt, wait_exponential

from config import settings
from utils.cache import get_cached_response, set_cached_response

logger = logging.getLogger(__name__)


class LLMService:
    """Service for LLM operations using LangChain and Ollama."""
    
    def __init__(self):
        """Initialize LLM service with Ollama Phi model."""
        self.llm = Ollama(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
            temperature=0.7,
            top_p=0.9,
            num_ctx=2048,
        )
        
        # Define prompt templates for different query types
        self.product_recommendation_template = PromptTemplate(
            input_variables=["concern", "budget", "room_size"],
            template="""You are an expert air filtration consultant for a U.S.-based company specializing in residential and commercial air filtration systems.

A customer has the following air quality concern: {concern}
Budget: ${budget} (if specified)
Room size: {room_size} square feet (if specified)

Based on this information, provide:
1. Analysis of the air quality concern
2. Key factors to consider for selecting an air filtration product
3. Recommended product categories and features
4. Maintenance and usage tips

Keep your response concise and professional."""
        )
        
        self.air_quality_analysis_template = PromptTemplate(
            input_variables=["symptoms", "environment"],
            template="""You are an air quality expert. A customer reports the following symptoms: {symptoms}
Environment: {environment}

Provide:
1. Possible air quality issues causing these symptoms
2. Health implications
3. Recommended filtration solutions
4. When to seek professional air quality testing

Keep your response informative and helpful."""
        )
        
        self.maintenance_advice_template = PromptTemplate(
            input_variables=["product_type", "usage_hours"],
            template="""You are a maintenance expert for air filtration systems.

Product type: {product_type}
Usage hours: {usage_hours}

Provide maintenance advice including:
1. Filter replacement schedule
2. Cleaning procedures
3. Troubleshooting common issues
4. Optimal usage patterns

Keep your response practical and easy to follow."""
        )
        
        self.general_inquiry_template = PromptTemplate(
            input_variables=["query"],
            template="""You are a helpful assistant for an air filtration company.

Customer question: {query}

Provide a helpful, accurate response. If the question is outside your expertise, suggest contacting customer support."""
        )
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def process_query(
        self,
        query_text: str,
        query_type: str,
        concern: Optional[str] = None,
        budget: Optional[float] = None,
        room_size: Optional[float] = None,
        symptoms: Optional[str] = None,
        environment: Optional[str] = None,
        product_type: Optional[str] = None,
        usage_hours: Optional[int] = None,
    ) -> dict:
        """Process a query using LangChain and Ollama Phi."""
        
        # Check cache first
        cached_response = await get_cached_response(query_text)
        if cached_response:
            logger.info(f"Cache hit for query: {query_text[:50]}...")
            return {
                "response": cached_response,
                "cache_hit": True,
                "response_time_ms": 0,
            }
        
        start_time = time.time()
        
        try:
            response = None
            
            if query_type == "product_recommendation":
                chain = LLMChain(llm=self.llm, prompt=self.product_recommendation_template)
                response = chain.run(
                    concern=concern or "general air quality improvement",
                    budget=budget or "flexible",
                    room_size=room_size or "not specified",
                )
            
            elif query_type == "air_quality_analysis":
                chain = LLMChain(llm=self.llm, prompt=self.air_quality_analysis_template)
                response = chain.run(
                    symptoms=symptoms or query_text,
                    environment=environment or "not specified",
                )
            
            elif query_type == "maintenance_advice":
                chain = LLMChain(llm=self.llm, prompt=self.maintenance_advice_template)
                response = chain.run(
                    product_type=product_type or "standard air filter",
                    usage_hours=usage_hours or 0,
                )
            
            else:  # general_inquiry
                chain = LLMChain(llm=self.llm, prompt=self.general_inquiry_template)
                response = chain.run(query=query_text)
            
            response_time_ms = int((time.time() - start_time) * 1000)
            
            # Cache the response
            await set_cached_response(query_text, response)
            
            logger.info(f"Query processed successfully in {response_time_ms}ms")
            
            return {
                "response": response,
                "cache_hit": False,
                "response_time_ms": response_time_ms,
            }
        
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            raise
    
    async def generate_recommendations(
        self,
        query_context: str,
        available_products: list[dict],
    ) -> list[dict]:
        """Generate product recommendations based on query context."""
        
        prompt = PromptTemplate(
            input_variables=["context", "products"],
            template="""Based on the following customer query context: {context}

And these available products: {products}

Rank these products by relevance (1-10 score) and provide brief reasoning for each.
Format your response as a JSON array with objects containing: product_name, relevance_score (0-1), reasoning."""
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        
        try:
            response = chain.run(
                context=query_context,
                products=str(available_products),
            )
            
            # Parse and return recommendations
            logger.info("Recommendations generated successfully")
            return self._parse_recommendations(response)
        
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return []
    
    def _parse_recommendations(self, response: str) -> list[dict]:
        """Parse LLM recommendations response."""
        try:
            import json
            # Try to extract JSON from response
            start_idx = response.find('[')
            end_idx = response.rfind(']') + 1
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
        except Exception as e:
            logger.error(f"Error parsing recommendations: {e}")
        
        return []
    
    async def health_check(self) -> bool:
        """Check if Ollama service is available."""
        try:
            # Try a simple prompt
            response = self.llm("test")
            return bool(response)
        except Exception as e:
            logger.error(f"Ollama health check failed: {e}")
            return False


# Singleton instance
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """Get or create LLM service instance."""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
