from setuptools import setup, find_packages

setup(
    name="devops-project-bootstrapper",
    version="1.0.0",
    description="Scaffold production-ready service repositories in seconds",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "click>=8.0",
        "jinja2>=3.1",
        "pyyaml>=6.0",
    ],
    extras_require={
        "dev": ["pytest>=8.0", "pytest-cov"],
    },
    entry_points={
        "console_scripts": [
            "bootstrapper=bootstrapper.cli:main",
        ],
    },
    python_requires=">=3.11",
)
