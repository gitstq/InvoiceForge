from setuptools import setup, find_packages

setup(
    name="invoiceforge",
    version="0.1.0",
    description="Lightweight open-source invoice and billing management engine",
    long_description=(
        "InvoiceForge is a complete invoice management solution with "
        "CLI and web dashboard. Zero external dependencies."
    ),
    author="InvoiceForge Contributors",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "invoiceforge=invoiceforge.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Office/Business :: Financial :: Invoicing",
    ],
)
