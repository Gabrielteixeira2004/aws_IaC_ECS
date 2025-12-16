import subprocess
import shutil

def test_docker_build_works():
    """
    Verifies that the Docker image builds successfully.
    This simulates what CDK does during deploy.
    """
    # Check if docker is installed first
    if not shutil.which("docker"):
        print("⚠️ Docker not found, skipping build test.")
        return

    print("🐳 Testing Docker Build...")
    
    # Run 'docker build' command
    # -f app/worker/Dockerfile : Use the specific file
    # . : Use the root context
    result = subprocess.run(
        ["docker", "build", "-f", "app/worker/Dockerfile", "."],
        capture_output=True,
        text=True
    )

    # If return code is not 0, the build failed
    if result.returncode != 0:
        print("❌ Docker Build Failed Logs:")
        print(result.stderr)
    
    assert result.returncode == 0, "Docker build failed! Check logs above."