# What is an AI agent?

A chatbot usually responds to a message. An AI agent can also choose and use tools to complete a task.

A simple tool-using agent follows this cycle:

1. **Observe** the user's request.
2. **Decide** whether a tool is needed.
3. **Act** by calling an approved tool.
4. **Observe** the tool result.
5. **Respond** to the user.

The model does not execute tools itself. Your Python application receives the model's tool request, validates it, runs the function and sends the result back.

## Main building blocks

- Model: generates responses and tool requests.
- Instructions: define the agent's role.
- Tools: ordinary Python functions exposed to the agent.
- Orchestrator: your application, which controls the tool loop.

Start with read-only or low-risk tools. Require human approval before an agent performs actions such as sending messages, deleting data or changing accounts.

![一篇文章读懂AI-Agent-MCP-Skills_人工智能_Violet1231_-DAMO开发者矩阵](https://images.openai.com/static-rsc-4/RTjluz-rDEeQLZPwZTogH2gyBe1xFMFJFgacb0tMAqkQCwxEzW27wmqlOYKtFedpVnG8OH11xKfDn915UQraJPxSZOsXanNX3pOrX3bwjgQeJD6FhdNdolmq5SvsNrPBFNr2g9d-Uwp2euHEYct_jEVGWUUwh7WDKYUNU0QHJ2AbwTMJH9MlHHvua81J8ddL?purpose=fullsize)
