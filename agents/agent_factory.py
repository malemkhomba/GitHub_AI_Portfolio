from agents.base_agent import BaseAgent


def create_agents() -> list[BaseAgent]:
    """
    Creates and returns a list of 5 customized AI agent instances.

    Returns:
        list[BaseAgent]: A list of initialized AI agent instances.
    """
    agent_data = [
        ("CodeOptimizer", "Specializes in refactoring Python code for performance and readability."),
        ("BugSleuth", "Expert at identifying and debugging complex logical errors in web applications."),
        ("UIDesigner", "Focused on creating modern, intuitive user interfaces and experiences."),
        ("DocGenius", "Automates writing comprehensive documentation and API specifications."),
        ("TestPilot", "Generates robust test suites including unit, integration, and end-to-end tests.")
    ]

    return [BaseAgent(name, persona) for name, persona in agent_data]

if __name__ == "__main__":
    # Example execution to display created agents
    agents = create_agents()
    print(f"Instantiated {len(agents)} agents:")
    for idx, agent in enumerate(agents, 1):
        metadata = agent.get_metadata()
        print(f"{idx}. {metadata['name']} - {metadata['persona']}")