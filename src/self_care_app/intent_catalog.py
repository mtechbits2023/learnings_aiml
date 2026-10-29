INTENT_CATALOG = {
    "balance_enquiry" : {
        "description" : "Check the customer's current balance.",
        "parameters" : {
            "account_type" : {
                "description": "The type of account to check",
                "required": False
            }
        },
    },

    "call_detail_retrieval": {
        "description": "Retrieve call history or call details.",
        "parameters": {
            "duration": {
                "description": "The requested time period.",
                "required": True,
            },
            "call_type": {
                "description": "Incoming, outgoing, or all calls.",
                "required": False,
            },
            "date_range": {
                "description": "The requested start and end dates.",
                "required": False,
            },
        },
    },

    "roaming_eligibility": {
        "description": "Check whether roaming is available to the customer.",
        "parameters": {
            "roaming_type": {
                "description": "International or domestic roaming.",
                "required": True,
            },
            "destination": {
                "description": "The requested country or region.",
                "required": True,
            },
        },
    },

    "roaming_activation": {
        "description": "Request activation of roaming.",
        "parameters": {
            "roaming_type": {
                "description": "International or domestic roaming.",
                "required": True,
            },
            "destination": {
                "description": "The requested country or region.",
                "required": True,
            },
        },
    },

    "raise_service_ticket": {
        "description": "Report a problem or raise a service request.",
        "parameters": {
            "issue_type": {
                "description": "The category of the reported problem.",
                "required": True,
            },
            "description": {
                "description": "A description of the problem.",
                "required": True,
            },
            "service": {
                "description": "The affected telecom service.",
                "required": False,
            },
        },
    },

    "unsupported_request": {
        "description": "Handle requests outside the supported scope.",
        "parameters": {},
    },    
}

