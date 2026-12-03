
from decimal import Decimal

from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder

from app.services.product_service import ProductService
from app.services.inventory_service import InventoryService
from app.services.agent_action_log_service import AgentActionLogService


# =====================================================
# CHECK INVENTORY
# =====================================================

def check_inventory(
    db: Session,
    product_name: str,
    session_id: str | None = None,
    user_input: str | None = None
) -> dict:

    action_log_service = AgentActionLogService(db)

    action_log = action_log_service.create_log({
        "session_id": session_id,
        "user_input": user_input or f"Check inventory for {product_name}",
        "detected_intent": "CHECK_INVENTORY",
        "action_name": "CHECK_INVENTORY",
        "action_parameters": {
            "product_name": product_name
        },
        "confirmation_required": False,
        "confirmation_status": "NOT_REQUIRED",
        "execution_status": "PENDING"
    })

    try:

        product_service = ProductService(db)

        products = product_service.search_products(
            product_name
        )

        if not products:

            result = {
                "success": False,
                "status": "PRODUCT_NOT_FOUND",
                "message": f"No product found for '{product_name}'.",
                "products": []
            }

            action_log_service.update_execution_status(
                log=action_log,
                execution_status="SUCCESS",
                execution_result=jsonable_encoder(result)
            )

            return result

        if len(products) > 1:

            result = {
                "success": False,
                "status": "MULTIPLE_PRODUCTS_FOUND",
                "message": "Multiple products found. Please specify the product.",
                "products": [
                    {
                        "product_id": str(product.id),
                        "product_name": product.name
                    }
                    for product in products
                ]
            }

            action_log_service.update_execution_status(
                log=action_log,
                execution_status="SUCCESS",
                execution_result=jsonable_encoder(result)
            )

            return result

        product = products[0]

        inventory_service = InventoryService(db)

        inventory = inventory_service.get_product_inventory(
            product.id
        )

        if inventory is None:

            result = {
                "success": False,
                "status": "INVENTORY_NOT_FOUND",
                "message": "Inventory information was not found.",
                "products": []
            }

            action_log_service.update_execution_status(
                log=action_log,
                execution_status="SUCCESS",
                execution_result=jsonable_encoder(result)
            )

            return result

        result = {
            "success": True,
            "status": "INVENTORY_FOUND",
            "message": "Inventory retrieved successfully.",
            "inventory": inventory
        }

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="SUCCESS",
            execution_result=jsonable_encoder(result)
        )

        return result

    except Exception as exc:

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="FAILED",
            error_message=str(exc)
        )

        raise


# =====================================================
# CHECK LOW STOCK
# =====================================================

def check_low_stock(
    db: Session,
    session_id: str | None = None,
    user_input: str | None = None
) -> dict:

    action_log_service = AgentActionLogService(db)

    action_log = action_log_service.create_log({
        "session_id": session_id,
        "user_input": user_input or "Check low stock products",
        "detected_intent": "CHECK_LOW_STOCK",
        "action_name": "CHECK_LOW_STOCK",
        "action_parameters": {},
        "confirmation_required": False,
        "confirmation_status": "NOT_REQUIRED",
        "execution_status": "PENDING"
    })

    try:

        inventory_service = InventoryService(db)

        low_stock_products = (
            inventory_service.get_low_stock_products()
        )

        if not low_stock_products:

            result = {
                "success": True,
                "status": "NO_LOW_STOCK",
                "message": "All products have sufficient stock.",
                "total_products": 0,
                "products": []
            }

        else:

            result = {
                "success": True,
                "status": "LOW_STOCK_FOUND",
                "message": "Low stock products retrieved successfully.",
                "total_products": len(low_stock_products),
                "products": low_stock_products
            }

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="SUCCESS",
            execution_result=jsonable_encoder(result)
        )

        return result

    except Exception as exc:

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="FAILED",
            error_message=str(exc)
        )

        raise


# =====================================================
# GET INVENTORY SUMMARY
# =====================================================

def get_inventory_summary(
    db: Session,
    session_id: str | None = None,
    user_input: str | None = None
) -> dict:

    action_log_service = AgentActionLogService(db)

    action_log = action_log_service.create_log({
        "session_id": session_id,
        "user_input": user_input or "Get inventory summary",
        "detected_intent": "GET_INVENTORY_SUMMARY",
        "action_name": "GET_INVENTORY_SUMMARY",
        "action_parameters": {},
        "confirmation_required": False,
        "confirmation_status": "NOT_REQUIRED",
        "execution_status": "PENDING"
    })

    try:

        product_service = ProductService(db)

        products = product_service.get_all_products()

        inventory_service = InventoryService(db)

        total_products = len(products)
        in_stock_count = 0
        low_stock_count = 0
        out_of_stock_count = 0

        inventory_details = []

        for product in products:

            inventory = inventory_service.format_inventory(
                product
            )

            inventory_details.append(inventory)

            status = inventory["status"]

            if status == "IN_STOCK":
                in_stock_count += 1

            elif status == "LOW_STOCK":
                low_stock_count += 1

            elif status == "OUT_OF_STOCK":
                out_of_stock_count += 1

        result = {
            "success": True,
            "status": "INVENTORY_SUMMARY_GENERATED",
            "message": "Inventory summary generated successfully.",
            "summary": {
                "total_products": total_products,
                "in_stock_products": in_stock_count,
                "low_stock_products": low_stock_count,
                "out_of_stock_products": out_of_stock_count
            },
            "products": inventory_details
        }

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="SUCCESS",
            execution_result=jsonable_encoder(result)
        )

        return result

    except Exception as exc:

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="FAILED",
            error_message=str(exc)
        )

        raise


# =====================================================
# RESTOCK INVENTORY
# =====================================================

def restock_inventory(
    db: Session,
    product_name: str,
    quantity: Decimal,
    session_id: str | None = None,
    user_input: str | None = None
) -> dict:

    action_log_service = AgentActionLogService(db)

    action_log = action_log_service.create_log({
        "session_id": session_id,
        "user_input": user_input or f"Add {quantity} of {product_name} to inventory",
        "detected_intent": "RESTOCK_INVENTORY",
        "action_name": "RESTOCK_INVENTORY",
        "action_parameters": {
            "product_name": product_name,
            "quantity": str(quantity)
        },
        "confirmation_required": False,
        "confirmation_status": "NOT_REQUIRED",
        "execution_status": "PENDING"
    })

    try:

        # Validate quantity
        quantity = Decimal(str(quantity))

        if not quantity.is_finite() or quantity <= 0:
            raise ValueError(
                "Quantity must be a valid positive number."
            )

        if not product_name or not product_name.strip():
            raise ValueError("Product name is required.")

        # Search product
        product_service = ProductService(db)

        products = product_service.search_products(
            product_name.strip()
        )

        if not products:
            raise ValueError(
                f"Product '{product_name}' was not found."
            )

        # Identify exact product match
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

        # Execute existing inventory business logic
        inventory_service = InventoryService(db)

        adjustment_result = inventory_service.adjust_inventory(
            product_id=product.id,
            quantity=quantity,
            transaction_type="STOCK_IN",
            reason="Inventory replenishment through Lenden Voice"
        )

        # Create success result
        result = {
            "success": True,
            "status": "STOCK_REPLENISHED",
            "message": (
                f"Successfully added {quantity} "
                f"{product.unit} of {product.name} to inventory."
            ),
            "inventory_adjustment": jsonable_encoder(
                adjustment_result
            )
        }

        # Update action log
        action_log_service.update_execution_status(
            log=action_log,
            execution_status="SUCCESS",
            execution_result=jsonable_encoder(result)
        )

        return result

    except Exception as exc:

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="FAILED",
            error_message=str(exc)
        )

        raise


# =====================================================
# ADJUST INVENTORY STOCK
# =====================================================

def adjust_inventory_stock(
    db: Session,
    product_name: str,
    quantity: Decimal,
    transaction_type: str,
    reason: str,
    session_id: str | None = None,
    user_input: str | None = None
) -> dict:

    action_log_service = AgentActionLogService(db)

    action_log = action_log_service.create_log({
        "session_id": session_id,
        "user_input": user_input or (
            f"{transaction_type} adjustment of "
            f"{quantity} for {product_name}"
        ),
        "detected_intent": "ADJUST_INVENTORY",
        "action_name": "ADJUST_INVENTORY",
        "action_parameters": {
            "product_name": product_name,
            "quantity": str(quantity),
            "transaction_type": transaction_type,
            "reason": reason
        },
        "confirmation_required": False,
        "confirmation_status": "NOT_REQUIRED",
        "execution_status": "PENDING"
    })

    try:

        # ---------------------------------------------
        # VALIDATE QUANTITY
        # ---------------------------------------------

        quantity = Decimal(str(quantity))

        if not quantity.is_finite() or quantity <= 0:
            raise ValueError(
                "Quantity must be a valid positive number."
            )

        # ---------------------------------------------
        # VALIDATE TRANSACTION TYPE
        # ---------------------------------------------

        transaction_type = transaction_type.strip().upper()

        if transaction_type not in ("DAMAGE", "STOCK_OUT"):
            raise ValueError(
                "Transaction type must be DAMAGE or STOCK_OUT."
            )

        # ---------------------------------------------
        # VALIDATE PRODUCT NAME
        # ---------------------------------------------

        if not product_name or not product_name.strip():
            raise ValueError("Product name is required.")

        # ---------------------------------------------
        # VALIDATE REASON
        # ---------------------------------------------

        if not reason or not reason.strip():
            raise ValueError("Adjustment reason is required.")

        # ---------------------------------------------
        # SEARCH PRODUCT
        # ---------------------------------------------

        product_service = ProductService(db)

        products = product_service.search_products(
            product_name.strip()
        )

        if not products:
            raise ValueError(
                f"Product '{product_name}' was not found."
            )

        # ---------------------------------------------
        # IDENTIFY EXACT PRODUCT MATCH
        # ---------------------------------------------

        exact_matches = [
            product
            for product in products
            if product.name.strip().lower()
            == product_name.strip().lower()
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

        # ---------------------------------------------
        # EXECUTE INVENTORY ADJUSTMENT
        # ---------------------------------------------

        inventory_service = InventoryService(db)

        adjustment_result = inventory_service.adjust_inventory(
            product_id=product.id,
            quantity=quantity,
            transaction_type=transaction_type,
            reason=reason.strip()
        )

        # ---------------------------------------------
        # SUCCESS RESULT
        # ---------------------------------------------

        result = {
            "success": True,
            "status": "INVENTORY_ADJUSTED",
            "message": (
                f"Successfully adjusted {product.name} inventory."
            ),
            "inventory_adjustment": jsonable_encoder(
                adjustment_result
            )
        }

        # ---------------------------------------------
        # UPDATE ACTION LOG
        # ---------------------------------------------

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="SUCCESS",
            execution_result=jsonable_encoder(result)
        )

        return result

    except ValueError as exc:

        result = {
            "success": False,
            "status": "ADJUSTMENT_REJECTED",
            "message": str(exc)
        }

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="FAILED",
            execution_result=jsonable_encoder(result),
            error_message=str(exc)
        )

        return result

    except Exception as exc:

        action_log_service.update_execution_status(
            log=action_log,
            execution_status="FAILED",
            error_message=str(exc)
        )

        raise
