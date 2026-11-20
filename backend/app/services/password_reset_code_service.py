"""One-time email challenges for password recovery, shared by all workers."""
import hashlib
import hmac
import secrets

from redis.exceptions import RedisError

from app.config import settings
from app.core.exceptions import ServiceException
from app.core.redis_client import redis_client
from app.services.email_verification_service import EmailVerificationService


# Reserve the mailbox before SMTP. Across workers only the current sender can
# publish a code, and only after the mail provider has accepted its message.
_RESERVE = """
if redis.call('exists', KEYS[1]) == 1 then return 0 end
local count = tonumber(redis.call('get', KEYS[2]) or '0')
if count >= tonumber(ARGV[2]) then return 0 end
if redis.call('incr', KEYS[2]) == 1 then redis.call('expire', KEYS[2], 3600) end
redis.call('set', KEYS[1], ARGV[1], 'EX', 60)
return 1
"""

_ACTIVATE = """
if redis.call('get', KEYS[1]) ~= ARGV[1] then return 0 end
redis.call('hset', KEYS[2], 'digest', ARGV[2], 'remaining', 5)
redis.call('expire', KEYS[2], ARGV[3])
return 1
"""

_CONSUME = """
local expected = redis.call('hget', KEYS[1], 'digest')
if not expected then return 0 end
if expected == ARGV[1] then
    redis.call('del', KEYS[1])
    return 1
end
if redis.call('hincrby', KEYS[1], 'remaining', -1) <= 0 then
    redis.call('del', KEYS[1])
end
return 0
"""


class PasswordResetCodeService:
    @staticmethod
    def require_enabled():
        if not settings.PASSWORD_RESET_ENABLED:
            raise ServiceException(503, "自助找回密码暂未开放", "RESET_UNAVAILABLE")

    @staticmethod
    def _eval(script, keys, *args):
        if redis_client.client is None:
            raise ServiceException(503, "找回密码服务暂不可用", "RESET_UNAVAILABLE")
        try:
            return redis_client.client.eval(script, len(keys), *keys, *args)
        except RedisError:
            raise ServiceException(503, "找回密码服务暂不可用", "RESET_UNAVAILABLE") from None

    @staticmethod
    def _challenge(user):
        email = user.email.strip().lower()
        address = hashlib.sha256(email.encode()).hexdigest()
        return f"password_reset:v1:{user.id}:{user.token_version}:{address}"

    @staticmethod
    def _digest(key, code):
        return hmac.new(settings.JWT_SECRET_KEY.encode(), f"{key}:{code}".encode(), hashlib.sha256).hexdigest()

    @classmethod
    def send(cls, email, user):
        cls.require_enabled()
        if not settings.SMTP_USE_TLS or not EmailVerificationService._smtp_ready():
            raise ServiceException(503, "找回密码邮件服务暂不可用", "EMAIL_SERVICE_NOT_CONFIGURED")
        mailbox = hashlib.sha256(email.strip().lower().encode()).hexdigest()
        scope = "send" if user else "unmatched"
        cooldown = f"password_reset:{scope}:{mailbox}"
        nonce = secrets.token_hex(16)
        if not cls._eval(_RESERVE, [cooldown, f"{cooldown}:hour"], nonce,
                         max(1, settings.AUTH_EMAIL_CODE_RATE_LIMIT_PER_HOUR)):
            raise ServiceException(429, "验证码申请过于频繁，请稍后再试", "RATE_LIMITED")
        if user is None:
            return
        key = cls._challenge(user)
        code = f"{secrets.randbelow(1000000):06d}"
        EmailVerificationService.deliver_code(user.email, code)
        ttl = max(1, settings.EMAIL_VERIFICATION_EXPIRE_MINUTES) * 60
        if not cls._eval(_ACTIVATE, [cooldown, key], nonce, cls._digest(key, code), ttl):
            raise ServiceException(503, "验证码已更新，请稍后重新申请", "RESET_UNAVAILABLE")

    @classmethod
    def consume(cls, user, code):
        cls.require_enabled()
        if user is None or not isinstance(code, str) or len(code) != 6 or not code.isascii() or not code.isdigit():
            raise ServiceException(400, "验证码无效或已过期", "EMAIL_CODE_INVALID")
        key = cls._challenge(user)
        if not cls._eval(_CONSUME, [key], cls._digest(key, code)):
            raise ServiceException(400, "验证码无效或已过期", "EMAIL_CODE_INVALID")
