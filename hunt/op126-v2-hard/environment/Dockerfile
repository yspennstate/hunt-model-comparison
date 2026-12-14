FROM python:3.12.16-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
ENV PYTHONDONTWRITEBYTECODE=1
RUN pip install --no-cache-dir numpy==2.1.3
RUN useradd -m -u 1000 agent && mkdir -p /app && chown 1000:1000 /app
USER root
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates xz-utils ripgrep bash && rm -rf /var/lib/apt/lists/* && curl -fsSL -o /tmp/node.tar.xz https://nodejs.org/dist/v22.12.0/node-v22.12.0-linux-x64.tar.xz && echo '22982235e1b71fa8850f82edd09cdae7e3f32df1764a9ec298c72d25ef2c164f  /tmp/node.tar.xz' | sha256sum -c - && tar -xJf /tmp/node.tar.xz -C /usr/local --strip-components=1 && rm /tmp/node.tar.xz && npm install -g @openai/codex@0.177.3 @anthropic-ai/claude-code@2.1.346 && codex --version
USER root
RUN mkdir -p /etc/claude-code && printf %s '{"permissions":{"deny":["WebSearch","WebFetch"]}}' > /etc/claude-code/managed-settings.json
USER 1000:1000
WORKDIR /app
