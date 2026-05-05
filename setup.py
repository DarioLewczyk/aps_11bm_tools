from setuptools import setup, find_packages

setup(
    name = 'aps_11bm_tools',
    version= '1.0.0',
    packages = find_packages(where = 'src'),
    package_dir = {'':'src'},
    install_requires = [
        'plotly',
        'numpy',
        'pandas',
        'topas_tools',
    ],
    entry_points={
        'console_scripts': [

        ],
    },
    author= 'Dario C. Lewczyk',
    author_email='darlewczyk@gmail.com',
    description='A set of tools to convert and parse data from an experiment at the APS BL 11BM',
    long_description=open('README.md').read(),
    long_description_content_type = 'text/markdown',
    url = 'https://github.com/DarioLewczyk/aps_11bm_tools.git',
    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    python_requires = '>=3.6',
)
