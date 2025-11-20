# Explicitly specify platform for cross-platform builds (Lambda requires linux/amd64)
FROM --platform=linux/amd64 public.ecr.aws/lambda/python:3.12

# Set working directory
WORKDIR /var/task

# Separate layer for dependency installation to leverage Docker layer caching
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy the Lambda handler source
COPY . .

# Handler - will be overridden by ImageConfig.Command in SAM template if specified
CMD ["handlers.router.lambda_handler"]

