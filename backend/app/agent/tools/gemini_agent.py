
from google import genai
from google.genai import types
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.core.config import settings

from app.agent.tools.inventory_tools import (
    check_inventory,
    check_low_stock,
    get_inventory_summary,
    restock_inventory,
    adjust_inventory_stock
)

from app.agent.tools.sales_tools import (
    get_today_sales,
    get_sales_summary,
    create_sale
)

from app.services.conversation_service import ConversationService


class GeminiAgent:

    def __init__(self, db: Session):

        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )

        self.model = settings.gemini_model
        self.db = db

        self.conversation_service = ConversationService(db)

    def generate_response(
        self,
        user_message: str,
        session_id: str | None = None
    ) -> str:

        # =================================================
        # DEFINE CHECK INVENTORY FUNCTION
        # =================================================

        inventory_function = types.FunctionDeclaration(
            name="check_inventory",
            description=(
                "Check the current inventory stock of a specific product."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "product_name": types.Schema(
                        type=types.Type.STRING,
                        description="Name of the product to check."
                    )
                },
                required=["product_name"]
            )
        )

        # =================================================
        # DEFINE CHECK LOW STOCK FUNCTION
        # =================================================

        low_stock_function = types.FunctionDeclaration(
            name="check_low_stock",
            description=(
                "Retrieve all products whose current stock is "
                "less than or equal to their minimum stock. "
                "Use this when the user asks which products "
                "are running low or need restocking."
            )
        )

        # =================================================
        # DEFINE INVENTORY SUMMARY FUNCTION
        # =================================================

        inventory_summary_function = types.FunctionDeclaration(
            name="get_inventory_summary",
            description=(
                "Generate a complete inventory summary. "
                "Use this when the user asks for total products, "
                "overall stock position, inventory overview, "
                "or counts of in-stock, low-stock and out-of-stock products."
            )
        )

        # =================================================
        # DEFINE RESTOCK INVENTORY FUNCTION
        # =================================================

        restock_inventory_function = types.FunctionDeclaration(
            name="restock_inventory",
            description=(
                "Increase the available stock of a specific product. "
                "Use this function when the user explicitly asks to "
                "restock, add stock, replenish inventory, or purchase "
                "additional stock for a product. "
                "Provide the product name and quantity from the user's "
                "request. The backend records a STOCK_IN transaction. "
                "If the product name or quantity is unclear, ask the "
                "user for clarification. Never guess missing details."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "product_name": types.Schema(
                        type=types.Type.STRING,
                        description="Exact name of the product to restock."
                    ),
                    "quantity": types.Schema(
                        type=types.Type.NUMBER,
                        description="Quantity of stock to add."
                    )
                },
                required=["product_name", "quantity"]
            )
        )

        # =================================================
        # DEFINE ADJUST INVENTORY FUNCTION
        # =================================================

        adjust_inventory_function = types.FunctionDeclaration(
            name="adjust_inventory_stock",
            description=(
                "Reduce inventory stock for a specific product. "
                "Use DAMAGE when products are damaged, broken, expired, "
                "or spoiled. Use STOCK_OUT when the user explicitly asks "
                "to remove or reduce stock for another reason. "
                "Extract product name, quantity, transaction type and "
                "reason. If any required information is unclear, ask "
                "the user. Never guess missing details."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "product_name": types.Schema(
                        type=types.Type.STRING,
                        description="Exact name of the product."
                    ),
                    "quantity": types.Schema(
                        type=types.Type.NUMBER,
                        description="Quantity to remove from inventory."
                    ),
                    "transaction_type": types.Schema(
                        type=types.Type.STRING,
                        enum=["DAMAGE", "STOCK_OUT"],
                        description=(
                            "DAMAGE for damaged products; "
                            "STOCK_OUT for other stock removal."
                        )
                    ),
                    "reason": types.Schema(
                        type=types.Type.STRING,
                        description="Reason for removing the stock."
                    )
                },
                required=[
                    "product_name",
                    "quantity",
                    "transaction_type",
                    "reason"
                ]
            )
        )

        # =================================================
        # DEFINE TODAY SALES FUNCTION
        # =================================================

        today_sales_function = types.FunctionDeclaration(
            name="get_today_sales",
            description=(
                "Retrieve sales for TODAY ONLY (the current calendar date). "
                "Use this function only when the user explicitly asks about "
                "today, current day, or sales so far today. "
                "NEVER use this function for yesterday, previous days, "
                "historical dates, or date ranges. "
                "For yesterday or any past calendar date, use get_sales_summary."
            )
        )

        # =================================================
        # DEFINE DATE-SPECIFIC SALES FUNCTION
        # =================================================

        sales_summary_function = types.FunctionDeclaration(
            name="get_sales_summary",
            description=(
                "Retrieve sales for a SPECIFIC CALENDAR DATE. "
                "Use this function for yesterday, previous days, "
                "historical sales, or sales on a date mentioned by the user. "
                "For yesterday, calculate yesterday's date using the current "
                "calendar date and pass it as YYYY-MM-DD. "
                "For a specific date, use that exact date. "
                "NEVER use get_today_sales for historical sales."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "target_date": types.Schema(
                        type=types.Type.STRING,
                        description="Historical target date in YYYY-MM-DD format."
                    )
                },
                required=["target_date"]
            )
        )

        # =================================================
        # DEFINE CREATE SALE FUNCTION
        # =================================================

        create_sale_function = types.FunctionDeclaration(
            name="create_sale",
            description=(
                "Create and record a sale for a specific product. "
                "Use this function when the user explicitly asks to sell "
                "a product or record a sale. "
                "Provide the product name and quantity from the user's request. "
                "The backend validates stock availability, records the sale "
                "and deducts inventory. "
                "Never claim a sale is successful unless this function "
                "returns success. "
                "If product name or quantity is unclear, ask the user "
                "for clarification instead of calling this function."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "product_name": types.Schema(
                        type=types.Type.STRING,
                        description="Exact name of the product to sell."
                    ),
                    "quantity": types.Schema(
                        type=types.Type.NUMBER,
                        description="Quantity of the product to sell."
                    )
                },
                required=["product_name", "quantity"]
            )
        )

        # =================================================
        # REGISTER AVAILABLE TOOLS
        # =================================================

        inventory_tool = types.Tool(
            function_declarations=[
                inventory_function,
                low_stock_function,
                inventory_summary_function,
                restock_inventory_function,
                adjust_inventory_function,
                today_sales_function,
                sales_summary_function,
                create_sale_function
            ]
        )

        # =================================================
        # GET CURRENT DATE (INDIA TIMEZONE)
        # =================================================

        today = datetime.now(
            ZoneInfo("Asia/Kolkata")
        ).date()

        yesterday = today - timedelta(days=1)

        # =================================================
        # GEMINI SYSTEM INSTRUCTIONS
        # =================================================

        system_instruction = f"""
        You are the AI assistant of Lenden Voice.

        Your responsibility is to help users manage
        their products, inventory and sales.

        Today's date is {today.strftime("%Y-%m-%d")}.
        Yesterday's date is {yesterday.strftime("%Y-%m-%d")}.

        DATE HANDLING RULES:

        1. If the user asks about today's sales,
           call get_today_sales.

        2. If the user asks about yesterday's sales,
           call get_sales_summary with target_date
           "{yesterday.strftime("%Y-%m-%d")}".

        3. If the user asks about a specific historical date,
           call get_sales_summary with that exact date.

        4. Never ask the user to provide yesterday's date.

        5. Never use get_today_sales for historical sales.

        INVENTORY RULES:

        6. If the user asks about a specific product's stock,
           call check_inventory.

        7. If the user asks which products are running low,
           call check_low_stock.

        8. If the user asks for a complete inventory overview,
           call get_inventory_summary.

        INVENTORY RESTOCKING RULES:

        9. If the user explicitly asks to restock a product,
           add stock, or replenish inventory, call restock_inventory.

        10. Extract the product name and quantity from
            the user's request.

        11. If the product name or quantity is unclear,
            ask the user for clarification.
            Never guess missing restock details.

        12. Never claim that inventory was restocked unless
            restock_inventory returns success.

        13. After a successful restock, explain the result
            using the values returned by the backend.

        INVENTORY ADJUSTMENT RULES:

        14. If the user reports damaged, broken, expired,
            or spoiled products, call adjust_inventory_stock
            with transaction_type DAMAGE.

        15. If the user explicitly asks to remove stock for
            another reason, use transaction_type STOCK_OUT.

        16. Extract product name, quantity and reason from
            the user's request.

        17. If the product name, quantity or reason is unclear,
            ask the user for clarification. Never guess.

        18. Never claim that inventory was adjusted unless
            the backend confirms success.

        SALES CREATION RULES:

        19. If the user explicitly asks to sell a product
            or record a sale, call create_sale.

        20. Extract the product name and quantity from
            the user's request.

        21. If the product name or quantity is unclear,
            ask the user for clarification.
            Never guess missing sale details.

        22. Never claim that a sale was completed unless
            create_sale returns success.

        23. If the backend reports insufficient stock,
            explain the available quantity to the user.

        GENERAL RULES:

        24. Always use the available backend tools to retrieve
            actual sales and inventory information.

        25. Never invent sales figures or inventory values.

        26. If multiple tools are required to answer a question,
            call the relevant tools.

        27. Explain the retrieved results clearly and naturally.

        28. Never claim that an operation succeeded unless
            the backend tool confirms success.
        """

        # =================================================
        # LOAD PREVIOUS CONVERSATION HISTORY
        # =================================================

        conversation_contents = []

        if session_id:

            history = (
                self.conversation_service.get_conversation_history(
                    session_id=session_id,
                    limit=20
                )
            )

            for message in history:

                gemini_role = (
                    "model"
                    if message.role == "assistant"
                    else "user"
                )

                conversation_contents.append(
                    types.Content(
                        role=gemini_role,
                        parts=[
                            types.Part.from_text(
                                text=message.content
                            )
                        ]
                    )
                )

            # Save current user message.
            # History was loaded before saving to avoid duplication.

            self.conversation_service.save_message(
                session_id=session_id,
                role="user",
                content=user_message
            )

        # =================================================
        # ADD CURRENT USER MESSAGE
        # =================================================

        conversation_contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(
                        text=user_message
                    )
                ]
            )
        )

        # =================================================
        # EXECUTE BACKEND TOOL
        # =================================================

        def execute_tool(function_call):

            arguments = function_call.args or {}

            if function_call.name == "check_inventory":

                return check_inventory(
                    db=self.db,
                    product_name=arguments.get("product_name"),
                    session_id=session_id,
                    user_input=user_message
                )

            elif function_call.name == "check_low_stock":

                return check_low_stock(
                    db=self.db,
                    session_id=session_id,
                    user_input=user_message
                )

            elif function_call.name == "get_inventory_summary":

                return get_inventory_summary(
                    db=self.db,
                    session_id=session_id,
                    user_input=user_message
                )

            elif function_call.name == "restock_inventory":

                return restock_inventory(
                    db=self.db,
                    product_name=arguments.get("product_name"),
                    quantity=arguments.get("quantity"),
                    session_id=session_id,
                    user_input=user_message
                )

            elif function_call.name == "adjust_inventory_stock":

                return adjust_inventory_stock(
                    db=self.db,
                    product_name=arguments.get("product_name"),
                    quantity=arguments.get("quantity"),
                    transaction_type=arguments.get("transaction_type"),
                    reason=arguments.get("reason"),
                    session_id=session_id,
                    user_input=user_message
                )

            elif function_call.name == "get_today_sales":

                return get_today_sales(
                    db=self.db,
                    session_id=session_id,
                    user_input=user_message
                )

            elif function_call.name == "get_sales_summary":

                return get_sales_summary(
                    db=self.db,
                    target_date=arguments.get("target_date"),
                    session_id=session_id,
                    user_input=user_message
                )

            elif function_call.name == "create_sale":

                return create_sale(
                    db=self.db,
                    product_name=arguments.get("product_name"),
                    quantity=arguments.get("quantity"),
                    session_id=session_id,
                    user_input=user_message
                )

            return {
                "success": False,
                "message": "Requested function is not available."
            }

        # =================================================
        # GEMINI FUNCTION CALLING LOOP
        # =================================================

        max_iterations = 5

        for iteration in range(max_iterations):

            response = self.client.models.generate_content(
                model=self.model,
                contents=conversation_contents,
                config=types.GenerateContentConfig(
                    tools=[inventory_tool],
                    system_instruction=system_instruction
                )
            )

            # ---------------------------------------------
            # VALIDATE GEMINI RESPONSE
            # ---------------------------------------------

            if not response.candidates:

                raise RuntimeError(
                    "Gemini did not return any response candidates."
                )

            model_content = response.candidates[0].content

            # Preserve model response in conversation history

            conversation_contents.append(model_content)

            # ---------------------------------------------
            # FIND ALL FUNCTION CALLS
            # ---------------------------------------------

            function_calls = [
                part.function_call
                for part in model_content.parts
                if part.function_call is not None
            ]

            # ---------------------------------------------
            # FINAL TEXT RESPONSE
            # ---------------------------------------------

            if not function_calls:

                if response.text:
                    final_answer = response.text

                else:
                    final_answer = "\n".join(
                        part.text
                        for part in model_content.parts
                        if part.text
                    )

                # Save final assistant response.

                if session_id:

                    self.conversation_service.save_message(
                        session_id=session_id,
                        role="assistant",
                        content=final_answer
                    )

                return final_answer

            # ---------------------------------------------
            # EXECUTE ALL REQUESTED FUNCTIONS
            # ---------------------------------------------

            function_response_parts = []

            for function_call in function_calls:

                tool_result = execute_tool(
                    function_call
                )

                function_response_parts.append(
                    types.Part.from_function_response(
                        name=function_call.name,
                        response=jsonable_encoder(tool_result)
                    )
                )

            # ---------------------------------------------
            # SEND TOOL RESULTS BACK TO GEMINI
            # ---------------------------------------------

            conversation_contents.append(
                types.Content(
                    role="user",
                    parts=function_response_parts
                )
            )

        # =================================================
        # MAXIMUM ITERATIONS REACHED
        # =================================================

        raise RuntimeError(
            f"Gemini exceeded the maximum of {max_iterations} "
            "function-calling iterations without generating "
            "a final text response."
        )
