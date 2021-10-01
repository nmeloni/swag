
# `SWAG`
**SWAG** is a static website generator written in pure
[Python](https://www.python.org/) and aimed at publishing simple academics
websites. 

### Current feaures

* generates html pages from [Markdown](https://daringfireball.net/projects/markdown/) pages 
* code highlighting based one [Pygments](https://pygments.org/)
* [bibtex](https://pygments.org/) elementary parser for publication list


# Configuration

To install **SWAG** you must first make sure that the following dependencies are met:

- [Python](https://www.python.org/downloads/)
- [Python Markdown](https://python-markdown.github.io/)
- [Pygments](http://pygments.org/) (for code highlighting)

The easiest way to do so is to use
[pip](https://pip.pypa.io/en/latest/index.html): a package management
system for Python softwares. If Python is installed on your system *pip* should come with it, otherwise run

	::bash
	$ sudo apt-get install python-pip

For Mac users, the command

	::bash
    $ sudo easy_install pip

should do the work.

For Windows users installing the latest version of Python should
provide access to *pip* in PowerShell.

After that, simply run

	::bash
	$ sudo pip install markdown
	$ sudo pip install Pygments
	
You might get the following error if your network uses a proxy
	
	::bash
	Cannot fetch index base URL https://pypi.python.org/simple/

One solution is to specify your proxy configuration in the pip
command:

	::bash
	$ sudo pip --proxy=http://username:password@proxy.example.com:port/ 
    install markdown

You are now ready to install SWAG.

# Install

The easiest way to install SWAG is through [`git`](https://git-scm.com/):

	::bash
	$ git clone git@plmlab.math.cnrs.fr:melon359/swag.git
	
After that, on Linux system, simply run the `setup.py` script and SWAG
should be ready for usage. 

On other systems you have to make sure that the SWAG directory is added to the `PYTHONPATH` enviromnent variable, which can be a tedious endeavour.

# Quick start

The easiest way to create a new website after installing SWAG is to
`make` an empty directory and use the command

	::bash
	$ swag --quick-start
	
This will create a basic setup on which you can build upon. 

	::bash
	$ ls
	config.ini  content
	
The `.ini` file contains a series a fields that can be easily
modified. The `content` directory is where all your website data
should be located. You can now run 

	$ swag --build
	
to build your website in the `output` directory. You can run a local
server and open the `localhost:8000/` address in a web browser to try
it out. Python provides an easy way to open such a server:

	$ python -m http.server --directory output
