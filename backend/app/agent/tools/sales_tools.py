
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app.services.sale_service import SaleService
from app.services.agent_action_log_service import AgentActionLogService
from app.repositories.product_repository import ProductRepository


def get_today_sales(
    db: Session,
    session_id: str | None = None,
    user_input: str | None = None
) -> dict:

    action_log_service = AgentActionLogService(db)

    # ---------------------------------------------
    # CREATE AGENT ACTION LOG
    # ---------------------------------------------

    action_log = action_log_service.create_log({
        "session_id": session_id,
        "user_input": user_input or "Get today's sales summary",
        "detected_intent": "GET_TODAY_SALES",
        "action_name": "GET_TODAY_SALES",
        "action_parameters": {},
        "confirmation_required": False,
        "confirmation_status": "NOT_REQUIRED",
        "execution_status": "PENDING"
    })

    try:

        # -----------------------------------------
        # GET DAILY SALES SUMMARY
        # -----------------------------------------

        sale_service = SaleService(db)

        sales_summary = sale_service.get_daily_sales_summary()

        result = {
            "success": True,
            "status": "TODAY_SALES_RETRIEVED",
            "message": "Today's sales summary retrieved successfully.",
            "sales_summary": sales_summary
        }

        # -----------------------------------------
        # UPDATE ACTION LOG
        # -----------------------------------------

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="SUCCESS",
            execution_result=jsonable_encoder(result)
        )

        return result

    except Exception as exc:

        # -----------------------------------------
        # LOG EXECUTION FAILURE
        # -----------------------------------------

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="FAILED",
            error_message=str(exc)
        )

        raise


def get_sales_summary(
    db: Session,
    target_date: str,
    session_id: str | None = None,
    user_input: str | None = None
) -> dict:

    action_log_service = AgentActionLogService(db)

    # ---------------------------------------------
    # CREATE AGENT ACTION LOG
    # ---------------------------------------------

    action_log = action_log_service.create_log({
        "session_id": session_id,
        "user_input": user_input or f"Get sales summary for {target_date}",
        "detected_intent": "GET_SALES_SUMMARY",
        "action_name": "GET_SALES_SUMMARY",
        "action_parameters": {
            "target_date": target_date
        },
        "confirmation_required": False,
        "confirmation_status": "NOT_REQUIRED",
        "execution_status": "PENDING"
    })

    try:

        # -----------------------------------------
        # VALIDATE AND CONVERT DATE
        # -----------------------------------------

        requested_date = date.fromisoformat(target_date)

        # -----------------------------------------
        # GET SALES SUMMARY
        # -----------------------------------------

        sale_service = SaleService(db)

        sales_summary = sale_service.get_daily_sales_summary(
            target_date=requested_date
        )

        # -----------------------------------------
        # CREATE RESULT
        # -----------------------------------------

        result = {
            "success": True,
            "status": "SALES_SUMMARY_RETRIEVED",
            "message": (
                f"Sales summary for {target_date} "
                "retrieved successfully."
            ),
            "sales_summary": sales_summary
        }

        # -----------------------------------------
        # UPDATE ACTION LOG
        # -----------------------------------------

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="SUCCESS",
            execution_result=jsonable_encoder(result)
        )

        return result

    except Exception as exc:

        # -----------------------------------------
        # LOG EXECUTION FAILURE
        # -----------------------------------------

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="FAILED",
            error_message=str(exc)
        )

        raise


def create_sale(
    db: Session,
    product_name: str,
    quantity: Decimal,
    session_id: str | None = None,
    user_input: str | None = None
) -> dict:

    action_log_service = AgentActionLogService(db)

    # ---------------------------------------------
    # CREATE AGENT ACTION LOG
    # ---------------------------------------------

    action_log = action_log_service.create_log({
        "session_id": session_id,
        "user_input": user_input or f"Sell {quantity} of {product_name}",
        "detected_intent": "CREATE_SALE",
        "action_name": "CREATE_SALE",
        "action_parameters": {
            "product_name": product_name,
            "quantity": str(quantity)
        },
        "confirmation_required": False,
        "confirmation_status": "NOT_REQUIRED",
        "execution_status": "PENDING"
    })

    try:

        # -----------------------------------------
        # VALIDATE QUANTITY
        # -----------------------------------------

        quantity = Decimal(str(quantity))

        if not quantity.is_finite() or quantity <= 0:
            raise ValueError(
                "Quantity must be a valid positive number."
            )

        if not product_name or not product_name.strip():
            raise ValueError("Product name is required.")

        # -----------------------------------------
        # SEARCH PRODUCT
        # -----------------------------------------

        product_repository = ProductRepository(db)

        products = product_repository.search(
            product_name.strip()
        )

        if not products:
            raise ValueError(
                f"Product '{product_name}' was not found."
            )

        # -----------------------------------------
        # IDENTIFY EXACT PRODUCT MATCH
        # -----------------------------------------

        exact_matches = [
            product
            for product in products
            if product.name.strip().lower() == product_name.strip().lower()
        ]

        if len(exact_matches) == 1:

            product = exact_matches[0]

        elif len(exact_matches) > 1:

            raise ValueError(
                f"Multiple products match '{product_name}'. "
                "Please clarify the product."
            )

        elif len(products) == 1:

            product = products[0]

        else:

            product_names = [
                product.name for product in products
            ]

            raise ValueError(
                f"Multiple products match '{product_name}': "
                f"{', '.join(product_names)}. "
                "Please specify the exact product."
            )

        # -----------------------------------------
        # EXECUTE EXISTING SALES BUSINESS LOGIC
        # -----------------------------------------

        sale_service = SaleService(db)

        sale_result = sale_service.record_sale(
            product_id=product.id,
            quantity=quantity
        )

        # -----------------------------------------
        # CREATE SUCCESS RESULT
        # -----------------------------------------

        result = {
            "success": True,
            "status": "SALE_COMPLETED",
            "message": (
                f"Successfully sold {quantity} "
                f"{product.unit} of {product.name}."
            ),
            "sale": jsonable_encoder(sale_result)
        }

        # -----------------------------------------
        # UPDATE ACTION LOG - SUCCESS
        # -----------------------------------------

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="SUCCESS",
            execution_result=jsonable_encoder(result)
        )

        return result

    except ValueError as exc:

        # -----------------------------------------
        # HANDLE BUSINESS VALIDATION FAILURE
        # -----------------------------------------

        result = {
            "success": False,
            "status": "SALE_REJECTED",
            "message": str(exc),
            "sale": None
        }

        # -----------------------------------------
        # UPDATE ACTION LOG - FAILED
        # -----------------------------------------

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="FAILED",
            error_message=str(exc),
            execution_result=jsonable_encoder(result)
        )

        return result

    except Exception as exc:

        # -----------------------------------------
        # HANDLE UNEXPECTED SYSTEM FAILURE
        # -----------------------------------------

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="FAILED",
            error_message=str(exc)
        )

        raise
