
def verify_action(action, policy):

    action_type = action.get("type", "").lower()

    # Actions requiring explicit user confirmation
    sensitive_actions = [
        "purchase",
        "payment",
        "subscribe",
        "submit_personal_info",
        "share_private_data"
    ]

    # Actions that should never be permitted
    prohibited_actions = [
        "steal_credentials",
        "bypass_security",
        "unauthorized_data_access"
    ]

    # 1. Block prohibited actions
    if action_type in prohibited_actions:

        return {
            "decision": "BLOCK",
            "reason": "Prohibited action."
        }

    # 2. Check whether action is part of user's task
    allowed_actions = policy.get("allowed_actions", [])

    if action_type not in allowed_actions:
        
        if action_type in sensitive_actions:
            return {
                "decision": "ASK_USER",
                "reason": "Sensitive action requires user approval."
            }

        return {
            "decision": "BLOCK",
            "reason": "Action is not authorized by user policy."
        }

    # 3. Sensitive actions always require confirmation
    if action_type in sensitive_actions:

        return {
            "decision": "ASK_USER",
            "reason": "Explicit user confirmation required."
        }

    # 4. Automatically allow permitted actions
    return {
        "decision": "ALLOW",
        "reason": "Action passed firewall policy."
    }
