import logging

from pdf2zh_next.config.model import SettingsModel
from pdf2zh_next.config.translate_engine_model import OllamaSettings
from pdf2zh_next.config.translate_engine_model import TranslateEngineSettingError
from pdf2zh_next.translator.base_rate_limiter import BaseRateLimiter
from pdf2zh_next.translator.base_translator import BaseTranslator
from pdf2zh_next.translator.rate_limiter.qps_rate_limiter import QPSRateLimiter
from pdf2zh_next.translator.translator_impl.ollama import OllamaTranslator

logger = logging.getLogger(__name__)


def get_rate_limiter(qps: int | None) -> BaseRateLimiter | None:
    """Create rate limiter based on qps value."""
    if qps and qps > 0:
        return QPSRateLimiter(qps)
    return None


def _create_translator_instance(
    settings: SettingsModel,
    translator_config: OllamaSettings,
    rate_limiter: BaseRateLimiter | None,
) -> (BaseTranslator, int | None, int | None):
    """Create translator instance from translator_config."""
    if not isinstance(translator_config, OllamaSettings):
        raise TranslateEngineSettingError(
            "Only Ollama translation engine is supported in this build."
        )

    logger.info("Using Ollama translator")
    temp_settings = settings.model_copy()
    temp_settings.translate_engine_settings = translator_config
    translator = OllamaTranslator(temp_settings, rate_limiter)
    recommended_qps = getattr(translator, "pdf2zh_next_recommended_qps", None)
    recommended_pool_max_workers = getattr(
        translator, "pdf2zh_next_recommended_pool_max_workers", None
    )

    # Health check: perform a short translation ignoring cache to validate translator availability
    translator.translate("Hello", ignore_cache=True)
    return translator, recommended_qps, recommended_pool_max_workers


def get_translator(settings: SettingsModel) -> BaseTranslator:
    """Get main translator instance according to translate_engine_settings."""
    translator_config = settings.translate_engine_settings
    rate_limiter = get_rate_limiter(settings.translation.qps)
    translator, recommended_qps, recommended_pool_max_workers = (
        _create_translator_instance(
            settings=settings,
            translator_config=translator_config,
            rate_limiter=rate_limiter,
        )
    )
    if recommended_qps:
        settings.translation.qps = recommended_qps
        logger.info(f"Updated qps to {recommended_qps}")
    if recommended_pool_max_workers:
        settings.translation.pool_max_workers = recommended_pool_max_workers
        logger.info(f"Updated pool max workers to {recommended_pool_max_workers}")
    return translator


def get_term_translator(settings: SettingsModel) -> BaseTranslator | None:
    """Get term-extraction translator instance if configured.

    This translator uses a potentially different engine and separate rate limit
    from the main translation engine.
    """
    translator_config = settings.term_extraction_engine_settings
    if translator_config is None:
        return None

    # Prefer dedicated term_qps, fallback to main qps when not set
    term_qps = settings.translation.term_qps or settings.translation.qps
    rate_limiter = get_rate_limiter(term_qps)

    translator, recommended_qps, recommended_pool_max_workers = (
        _create_translator_instance(
            settings=settings,
            translator_config=translator_config,
            rate_limiter=rate_limiter,
        )
    )
    if recommended_qps:
        settings.translation.term_qps = recommended_qps
        logger.info(f"Updated term qps to {recommended_qps}")
    if recommended_pool_max_workers:
        settings.translation.term_pool_max_workers = recommended_pool_max_workers
        logger.info(f"Updated term pool max workers to {recommended_pool_max_workers}")
    return translator
