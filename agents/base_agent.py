class BaseAgent:
    """Base class defining core structure and capabilities for AI agents."""

    def __init__(self, name: str, persona: str) -> None:
        """
        Initializes a new BaseAgent instance.

        Args:
            name (str): The name of the agent.
            persona (str): The description of the agent's persona and purpose.
        """
        self.name = name
        self.persona = persona

    def generate_response(self, prompt: str) -> str:
        """
        Generates a standard response based on the agent's persona and the input prompt.

        Args:
            prompt (str): The input text to respond to.

        Returns:
            str: The generated response text.
        """
        return f"[{self.name} - Persona: {self.persona}] Replying to: '{prompt}'"

    def get_metadata(self) -> dict[str, str]:
        """
        Returns the metadata configuration for this agent.

        Returns:
            dict[str, str]: Agent metadata including name and persona.
        """
        return {
            "name": self.name,
            "persona": self.persona
        }