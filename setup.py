"""
Setup script for robotic hand controller package.
Supports: pip install -e .
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

with open("requirements.txt", "r", encoding="utf-8") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="robotic-hand-controller",
    version="1.0.0",
    description="Universal robotic hand control system for Unitree, Tesla, and generic servo hardware",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Robotic Hand Controller",
    packages=find_packages(exclude=["tests", "examples", "web_ui"]),
    install_requires=requirements,
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "robotic-hand=robotic_hand_controller.robotic_hand_controller:main_example",
        ],
    },
    include_package_data=True,
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Robotics",
    ],
)
