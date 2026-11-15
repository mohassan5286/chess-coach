from enum import Enum


class Response(Enum):
    GAME_REVIEW_SUCCESS = "game_review_success"
    GAME_REVIEW_FAILED  = "game_review_failed"
    GAME_REVIEW_EXISTS  = "game_review_exists"
    SIGNUP_SUCCESS      = "signup_success"
    SIGNUP_FAILED       = "signup_failed"
    USER_EXISTS         = "user_exists"
    LOGIN_SUCCESS       = "login_success"
    LOGIN_FAILED        = "login_failed"
    LOGOUT_SUCCESS      = "logout_success"
    PROFILE_SUCCESS     = "profile_success"
    PROFILE_FAILED      = "profile_failed"
    AGENT_SUCCESS       = "agent_success"
    AGENT_FAILED        = "agent_failed"
    AGENT_TIMEOUT       = "agent_timeout"
    AGENT_UNAVAILABLE   = "agent_unavailable"
