from ecologits.estimations.text import text_impacts
from ecologits.estimations.video import video_impacts
from ecologits.tracers.utils import ImpactsOutput, llm_impacts

from src.config.scenarios import Scenario

# Providers accepted by ecologits.estimations.text_impacts.
_TEXT_PROVIDERS = {"openai", "anthropic", "cohere", "google", "mistralai"}
_TEXT_PROVIDER_ALIASES = {"google_genai": "google"}


def compute_text_impacts(
    provider: str,
    model_name: str,
    output_token_count: int,
    datacenter_location: str | None = None,
) -> ImpactsOutput:
    """Estimate the impacts of a text generation request.

    Args:
        provider: EcoLogits provider ID (e.g. "google_genai", "openai").
        model_name: Provider-specific model name (e.g. "gpt-5.5").
        output_token_count: Number of generated tokens.
        datacenter_location: ISO 3166-1 alpha-3 zone; provider default when None.

    Returns:
        Impacts with model and electricity mix warnings.
    """
    text_provider = _TEXT_PROVIDER_ALIASES.get(provider, provider)
    if text_provider in _TEXT_PROVIDERS:
        return text_impacts(
            model_name=f"{text_provider}/{model_name}",
            input_tokens=0,
            output_tokens=output_token_count,
            provider=text_provider,
            datacenter_location=datacenter_location,
        )

    # shortcut: text_impacts has no Hugging Face support yet; drop once it does.
    return llm_impacts(
        provider=provider,
        model_name=model_name,
        output_token_count=output_token_count,
        request_latency=float("inf"),
        electricity_mix_zone=datacenter_location,
    )


def compute_scenario_impacts(
    scenario: Scenario,
    provider: str,
    model_name: str,
) -> ImpactsOutput:
    if scenario.modality == "text":
        return compute_text_impacts(
            provider=provider,
            model_name=model_name,
            output_token_count=scenario.output_token_count or 0,
        )

    return video_impacts(
        model_name=model_name,
        resolution=scenario.resolution or "1280x720",
        duration=scenario.duration or 5,
        with_audio=scenario.with_audio,
    )
