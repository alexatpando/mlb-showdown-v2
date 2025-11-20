#!/bin/bash
set -e

# Detect if we're on ARM64 (Apple Silicon) and need cross-platform builds
ARCH=$(uname -m)
if [ "$ARCH" = "arm64" ]; then
  echo "Detected ARM64 architecture. Setting up cross-platform build for x86_64 Lambda..."
  
  # Clear any cached buildx layers that might have wrong platform
  echo "Clearing Docker buildx cache to avoid platform conflicts..."
  # Remove broken builders first, then prune
  docker buildx rm multiarch 2>/dev/null || true
  docker builder prune -f >/dev/null 2>&1 || true
  
  # Ensure Docker buildx is available and set as default
  echo "Setting up Docker buildx builder for multi-platform builds..."
  if ! docker buildx inspect multiarch >/dev/null 2>&1; then
    echo "Creating new buildx builder..."
    docker buildx create --name multiarch --driver docker-container --use
  else
    echo "Using existing buildx builder..."
    # Boot the builder if it's inactive
    docker buildx inspect multiarch | grep -q "Status.*inactive" && {
      echo "Booting inactive builder..."
      docker buildx use multiarch
    } || docker buildx use multiarch 2>/dev/null || {
      echo "Builder exists but can't be used. Recreating..."
      docker buildx rm multiarch 2>/dev/null || true
      docker buildx create --name multiarch --driver docker-container --use
    }
  fi
  
  # Install buildx as default builder (makes regular docker build use buildx)
  echo "Configuring Docker to use buildx as default builder..."
  docker buildx install 2>/dev/null || true
  
  # Set environment variables for cross-platform build
  export DOCKER_DEFAULT_PLATFORM=linux/amd64
  export DOCKER_BUILDKIT=1
  
  echo "Building container image (x86_64 for Lambda)..."
  echo "Note: Using buildx directly (without --use-container) for better cross-platform support"
  
  # Clear SAM build cache to avoid platform-specific artifacts
  echo "Clearing SAM build cache..."
  rm -rf .aws-sam/build 2>/dev/null || true
  
  # Try building WITHOUT --use-container first
  # With buildx as default builder, regular docker build will use buildx for cross-platform
  # This avoids SAM's internal Docker daemon which has issues with cross-platform builds
  if ! sam build --template backend.yaml; then
    echo ""
    echo "⚠️  Build without --use-container failed."
    echo "   This might be due to missing dependencies or other issues."
    echo "   Check the error above for details."
    exit 1
  fi
else
  # On x86_64, regular build is fine
  echo "Building container image..."
  sam build --template backend.yaml
fi

# Deploy directly (SAM handles ECR push and ImageConfig automatically)
echo "Deploying to AWS..."
sam deploy --config-env backend --force-upload

echo "Deployment complete!"
echo ""
echo "To verify deployment, run:"
echo "  ./verify-deployment.sh"
