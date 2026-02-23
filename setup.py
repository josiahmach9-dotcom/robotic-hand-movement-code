"""
Setup script for robotic hand controller package.

Install with: pip install -e .
"""

from setuptools import setup, find_packages
from pathlib import Path

readme = (Path(__file__).parent / "README.md").read_text(encoding="utf-8", errors="ignore")

setup(
    name="robotic-hand-controller",
    version="1.0.0",
    description="Universal robotic hand control system for Unitree, Tesla, and generic servo hardware",
    long_description=readme,
    long_description_content_type="text/markdown",
    author="Robotic Hand Controller",
    packages=find_packages(),
    install_requires=[
        "pyserial>=3.5",
        "numpy>=1.21.0",
    ],
    extras_require={
        "web": ["flask>=2.3.0"],
        "dev": ["pytest>=7.0.0", "pytest-cov>=4.0.0"],
    },
    entry_points={
        "console_scripts": [
            "robotic-hand=robotic_hand_controller.controller:main",
            "robotic-hand-setup=robotic_hand_controller.setup_scripts:main",
        ],
    },
    include_package_data=True,
    python_requires=">=3.8",
)
