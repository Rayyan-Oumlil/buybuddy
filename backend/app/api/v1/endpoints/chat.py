"""
Chat endpoint for intelligent product search.
Uses LangGraph workflow to orchestrate agents.
"""

from fastapi import APIRouter, HTTPException
from app.core.config import settings
from app.models.schemas import ChatRequest, ChatResponse
from app.workflows.shopping_workflow import ShoppingWorkflow

router = APIRouter()

PAUSED_MESSAGE = (
    "Live search is paused on this demo, so I can't look up prices right now. "
    "Nothing is wrong with your question."
)

# Workflow singleton (lazy initialization)
_workflow = None
_workflow_lock = False  # Simple flag to prevent multiple initializations

def get_workflow():
    """Lazy initialization of workflow - only when needed."""
    global _workflow, _workflow_lock
    if _workflow is not None:
        return _workflow
    
    # Prevent multiple simultaneous initializations
    if _workflow_lock:
        # Wait a bit and retry
        import time
        time.sleep(0.1)
        if _workflow is not None:
            return _workflow
    
    _workflow_lock = True
    try:
        print("🔧 [Chat Endpoint] Initializing ShoppingWorkflow...")
        _workflow = ShoppingWorkflow()
        print("✅ [Chat Endpoint] ShoppingWorkflow initialized successfully!")
    except Exception as e:
        import traceback
        print(f"❌ [Chat Endpoint] CRITICAL: Failed to initialize workflow: {str(e)}")
        print(f"❌ [Chat Endpoint] Exception type: {type(e).__name__}")
        print(f"❌ [Chat Endpoint] Full traceback:")
        print(traceback.format_exc())
        _workflow = None
    finally:
        _workflow_lock = False
    
    return _workflow


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat endpoint that understands user queries and searches for products.
    Uses LangGraph workflow to orchestrate the process.
    Supports iterative searches with session_id.
    
    Example request:
    {
        "message": "Je veux un laptop gaming sous 1500€",
        "session_id": "optional-session-id"
    }
    
    Returns structured query information and product results.
    """
    if not settings.live_search:
        return ChatResponse(
            message=request.message,
            conversational_response=PAUSED_MESSAGE,
        )

    try:
        print(f"📥 Received chat request: message='{request.message[:100]}', session_id={request.session_id}")
        
        # Get workflow (lazy initialization)
        workflow = get_workflow()
        
        # Check if workflow is initialized
        if workflow is None:
            print("❌ ERROR: Workflow not initialized")
            return ChatResponse(
                message=request.message,
                structured_query=None,
                products=[],
                session_id=request.session_id,
                price_comparison=None,
                conversational_response=None,
                product_message=None,
                error="Workflow not initialized. Please check server logs."
            )
        
        print(f"✅ Workflow initialized, starting execution...")
        
        # Run the workflow with session_id
        try:
            print(f"🔄 Calling workflow.run() with message and session_id={request.session_id}")
            result = workflow.run(request.message, session_id=request.session_id)
            print(f"✅ Workflow execution completed. Result keys: {list(result.keys()) if result else 'None'}")
        except Exception as workflow_error:
            # If workflow.run() itself raises an exception, catch it here
            import traceback
            error_msg = f"Workflow execution failed: {str(workflow_error)}"
            try:
                print(f"❌ CRITICAL: Workflow.run() raised exception: {error_msg}")
                print(f"❌ Exception type: {type(workflow_error).__name__}")
                print(f"❌ Full traceback:")
                print(traceback.format_exc())
            except UnicodeEncodeError:
                print(f"❌ Workflow error: [Encoding error]")
                print(f"❌ Exception type: {type(workflow_error).__name__}")
            
            return ChatResponse(
                message=request.message,
                structured_query=None,
                products=[],
                session_id=request.session_id,
                price_comparison=None,
                conversational_response=None,
                product_message=None,
                error=error_msg
            )
        
        # Get session_id from result
        session_id = result.get("session_id")
        
        # If there's an error, return it in the response instead of raising
        if result.get("error"):
            error_msg = result.get("error")
            try:
                print(f"⚠️ Workflow error: {error_msg}")
            except UnicodeEncodeError:
                # Handle encoding errors for Windows console
                print(f"⚠️ Workflow error: [Unable to display error message due to encoding]")
            return ChatResponse(
                message=request.message,
                structured_query=result.get("structured_query"),
                products=result.get("products", []),
                session_id=session_id,
                price_comparison=result.get("price_comparison"),
                conversational_response=None,
                product_message=None,
                error=error_msg
            )
        
        # Check if we have any response at all
        has_response = (
            result.get("conversational_response") or 
            result.get("products") or 
            result.get("product_message")
        )
        
        if not has_response:
            # If no response, create a fallback message
            fallback_msg = "I couldn't generate a response for this request. Could you please rephrase your question?"
            try:
                print(f"⚠️ No response generated for: {request.message}")
            except UnicodeEncodeError:
                print(f"⚠️ No response generated for message")
            return ChatResponse(
                message=request.message,
                structured_query=result.get("structured_query"),
                products=result.get("products", []),
                session_id=session_id,
                price_comparison=result.get("price_comparison"),
                conversational_response=fallback_msg,
                product_message=None,
                error=None
            )
        
        # Ensure price_comparison is a dict if it exists and serialize Product objects
        price_comparison = result.get("price_comparison")
        if price_comparison is not None:
            try:
                # Convert to dict if needed
                if not isinstance(price_comparison, dict):
                    if hasattr(price_comparison, 'model_dump'):
                        price_comparison = price_comparison.model_dump()
                    elif hasattr(price_comparison, 'dict'):
                        price_comparison = price_comparison.dict()
                    else:
                        price_comparison = dict(price_comparison) if price_comparison else None
                
                # If it's a dict, serialize any Product objects inside
                if isinstance(price_comparison, dict):
                    # Serialize best_deal if it's a Product object
                    if "best_deal" in price_comparison and price_comparison["best_deal"]:
                        best_deal = price_comparison["best_deal"]
                        if hasattr(best_deal, 'model_dump'):
                            price_comparison["best_deal"] = best_deal.model_dump()
                        elif hasattr(best_deal, 'dict'):
                            price_comparison["best_deal"] = best_deal.dict()
                    
                    # Serialize price_comparison list if it contains Product objects
                    if "price_comparison" in price_comparison and isinstance(price_comparison["price_comparison"], list):
                        serialized_products = []
                        for item in price_comparison["price_comparison"]:
                            if hasattr(item, 'model_dump'):
                                serialized_products.append(item.model_dump())
                            elif hasattr(item, 'dict'):
                                serialized_products.append(item.dict())
                            else:
                                serialized_products.append(item)
                        price_comparison["price_comparison"] = serialized_products
            except Exception as e:
                # If serialization fails, log and set to None
                try:
                    print(f"Warning: Failed to serialize price_comparison: {str(e)}")
                except:
                    pass
                price_comparison = None
        
        # Build response - ensure all fields are valid
        try:
            # Ensure products is a list
            products_list = result.get("products", [])
            if not isinstance(products_list, list):
                products_list = []
            
            # Ensure message is a string
            message_str = str(request.message) if request.message else ""
            
            # Ensure session_id is a string or None
            session_id_str = str(session_id) if session_id else None
            
            # Ensure conversational_response and product_message are strings or None
            conversational_str = str(result.get("conversational_response")) if result.get("conversational_response") else None
            product_msg_str = str(result.get("product_message")) if result.get("product_message") else None
            
            response = ChatResponse(
                message=message_str,
                structured_query=result.get("structured_query"),
                products=products_list,
                session_id=session_id_str,
                price_comparison=price_comparison,
                conversational_response=conversational_str,
                product_message=product_msg_str,
                error=None
            )
            
            return response
        except Exception as response_error:
            # If building ChatResponse fails, return error in response
            import traceback
            error_msg = f"Error building response: {str(response_error)}"
            try:
                print(f"❌ Error building ChatResponse: {error_msg}")
                print(traceback.format_exc())
            except:
                pass
            
            # Try to return a minimal valid response
            try:
                return ChatResponse(
                    message=str(request.message) if hasattr(request, 'message') and request.message else "",
                    structured_query=None,
                    products=[],
                    session_id=str(request.session_id) if hasattr(request, 'session_id') and request.session_id else None,
                    price_comparison=None,
                    conversational_response=None,
                    product_message=None,
                    error=error_msg
                )
            except:
                # Absolute last resort - return dict directly
                return {
                    "message": str(request.message) if hasattr(request, 'message') and request.message else "",
                    "structured_query": None,
                    "products": [],
                    "session_id": str(request.session_id) if hasattr(request, 'session_id') and request.session_id else None,
                    "price_comparison": None,
                    "conversational_response": None,
                    "product_message": None,
                    "error": error_msg
                }
        
    except Exception as e:
        # Catch ALL exceptions (including HTTPException, ValidationError, etc.)
        # Always return a response, never raise
        import traceback
        error_msg = f"Error processing request: {str(e)}"
        try:
            print(f"❌ Exception in chat endpoint: {error_msg}")
            print(traceback.format_exc())
        except UnicodeEncodeError:
            print(f"❌ Exception in chat endpoint: [Encoding error]")
        
        # Return error in response format
        try:
            return ChatResponse(
                message=request.message if hasattr(request, 'message') else "",
                structured_query=None,
                products=[],
                session_id=getattr(request, 'session_id', None),
                price_comparison=None,
                conversational_response=None,
                product_message=None,
                error=error_msg
            )
        except Exception as response_error:
            # Even if ChatResponse fails, try to return a minimal response
            try:
                return ChatResponse(
                    message="",
                    structured_query=None,
                    products=[],
                    session_id=None,
                    price_comparison=None,
                    conversational_response=None,
                    product_message=None,
                    error=f"Critical error: {str(response_error)}"
                )
            except:
                # Last resort - this shouldn't happen but ensures we never raise
                raise HTTPException(status_code=500, detail="Critical error in error handling")

