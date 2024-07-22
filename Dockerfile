# Stage 1: Build
FROM python:3.11-slim as builder

WORKDIR /bot

# Install git
RUN apt-get update && \
    apt-get install -y --no-install-recommends git && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Clone the private repository using the username and token
RUN --mount=type=secret,id=GIT_USERNAME,mode=0444,required=true \
    --mount=type=secret,id=GIT_TOKEN,mode=0444,required=true \
    git clone https://$(cat /run/secrets/GIT_USERNAME):$(cat /run/secrets/GIT_TOKEN)@github.com/$(cat /run/secrets/GIT_USERNAME)/Logram.git

# Set the working directory to the cloned repository
WORKDIR /bot/Logram

# Install Python dependencies
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Run the main script
CMD ["python", "-m", "bot.main"]