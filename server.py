from http.server import HTTPServer, BaseHTTPRequestHandler

import sys
import urllib
import sqlite3
import MolDisplay
import molsql
import io

public_files = [ '/home.html', '/style.css', '/script.js', '/element.html', '/upload.html', '/select.html']
db = molsql.Database(reset=True)

class MyHandler( BaseHTTPRequestHandler ):

    def do_GET(self):

        if self.path in public_files:
            self.send_response( 200 )
            self.send_header( "Content-type", "text/html" )

            db.create_tables()

            fp = open( self.path[1:] )
            # [1:] to remove leading / so that file is found in current dir

            # load the specified file
            page = fp.read()
            fp.close()

            # create and send headers
            self.send_header( "Content-length", len(page) )
            self.end_headers()

            # send the contents
            self.wfile.write( bytes( page, "utf-8" ) )

        elif self.path == '/list':
            self.send_response( 200 )
            self.send_header( "Content-type", "text/html" )

            dict = db.get_mol()

            list_page = home_page

            for i in range(len(dict)):
                list_page = list_page + "    <li>" + dict[i] + "</li>\n        "

            list_page = list_page + page_mid
            
            for i in range(len(dict)):
                list_page = list_page + '            <option value="' + dict[i] + '">' + dict[i] + '</option>\n        '
                
            list_page = list_page + page_end

            self.send_header( "Content-length", len(list_page) )
            self.end_headers()

            self.wfile.write( bytes( list_page, "utf-8" ) )

        else:
            # if the requested URL is not one of the public_files
            self.send_response( 404 )
            self.end_headers()
            self.wfile.write( bytes( "404: not found", "utf-8" ) )

    def do_POST(self):
        if self.path == "/element_add":
            content_length = int(self.headers['Content-Length'])
            body = self.rfile.read(content_length)

            post_data = urllib.parse.parse_qs( body.decode( 'utf-8' ) )

            db['Elements'] = (int(post_data['eNum'][0]), post_data['eCode'][0],
                              post_data['eName'][0], post_data['eCol1'][0],
                              post_data['eCol2'][0], post_data['eCol3'][0],
                              float(post_data['eRad'][0]))

            message = "Element Added"

            self.send_response( 200 )
            self.send_header( "Content-type", "text/plain" )
            self.send_header( "Content-length", len(message) )
            self.end_headers()

            self.wfile.write( bytes( message, "utf-8" ) )

        elif self.path == "/element_rem":
            content_length = int(self.headers['Content-Length'])
            body = self.rfile.read(content_length)

            post_data = urllib.parse.parse_qs( body.decode( 'utf-8' ) )

            db.rem_element(post_data['eRem'][0])

            message = "Element Removed"

            self.send_response( 200 )
            self.send_header( "Content-type", "text/plain" )
            self.send_header( "Content-length", len(message) )
            self.end_headers()

            self.wfile.write( bytes( message, "utf-8" ) )

        elif self.path == "/upload":

            molecule = MolDisplay.Molecule();
            
            content_length = int(self.headers['Content-Length'])
            string = self.rfile.read(content_length).decode('ascii')
                
            fd = io.StringIO(string)
            temp = io.StringIO(string)
            
            temp.readline()
            name_find = temp.readline()
            
            while name_find[0:6] != '------':
                name_find = temp.readline()
            
            name_find = temp.readline()
            name_find = temp.readline()
            name_find = temp.readline()
            
            name_find = name_find.strip()
            
            fd.readline()
            fd.readline()
            fd.readline()
            fd.readline()

            db.add_molecule(name_find, fd)

            self.send_response( 200 )
            self.send_header( "Content-type", "text/html" )

            fp = open('upload.html')
            page = fp.read()
            fp.close()

            # create and send headers
            self.send_header( "Content-length", len(page) )
            self.end_headers()

            # send the contents
            self.wfile.write( bytes( page, "utf-8" ) )
            
        elif self.path == "/select":

            
            content_length = int(self.headers['Content-Length'])
            string = self.rfile.read(content_length).decode('ascii')
                
            string = string[11:].strip()
            
            MolDisplay.radius = db.radius()
            MolDisplay.element_name = db.element_name()
            MolDisplay.header += db.radial_gradients()
            
            mol = db.load_mol(string)
            
            page = select_page1 + mol.svg() + select_page2

            self.send_response( 200 )
            self.send_header( "Content-type", "text/html" )
            self.send_header( "Content-length", len(page) )
            self.end_headers()

            self.wfile.write( bytes( page, "utf-8" ) )


        elif self.path == "/test":
            dict = db.element_name()

            message = "Print?"

            print(dict)

            self.send_response( 200 )
            self.send_header( "Content-type", "text/plain" )
            self.send_header( "Content-length", len(message) )
            self.end_headers()

            self.wfile.write( bytes( message, "utf-8" ) )

        elif self.path == "/temp":
            
            dict = db.get_mol()

            print(dict)

            message = "Printing Molecules"

            self.send_response( 200 )
            self.send_header( "Content-type", "text/plain" )
            self.send_header( "Content-length", len(message) )
            self.end_headers()

            self.wfile.write( bytes( message, "utf-8" ) )


home_page = """<html>
    <head>
        <script src="https://ajax.googleapis.com/ajax/libs/jquery/3.6.3/jquery.min.js"> </script>
        <script src="script.js" /></script>
        <link rel="stylesheet" type="text/css" href="style.css" />
        <title> Molecule List </title>
    </head>
    <body>
        <ul id="mol_list">
        """
        
page_mid = """</ul>
        <form action='select' enctype="application/x-www-form-urlencoded" method="post">
            <p>
                <label for="mol_select">Select molecule to display:</label>
                <select id="mol_select" name="mol_select">
"""

page_end = """
        </select>
            </p>
            <p>
                <input type="submit" value="Select"/>
            </p>
        </form>
        <p><a href="home.html">back</a></p>
    </body>
</html>
"""

select_page1 = """<html>
    <head>
        <script src="https://ajax.googleapis.com/ajax/libs/jquery/3.6.3/jquery.min.js"> </script>
        <script src="script.js" /></script>
        <link rel="stylesheet" type="text/css" href="style.css" />
        <title> Molecule Display </title>
    </head>
    <body>
        <p><button><a href="list">Show List</a></button></p>
        <p><a href="home.html">back</a></p>
        <div id="svg_box">
            """
            
select_page2 = """</div>
    </body>
</html>"""

httpd = HTTPServer( ( 'localhost', int(sys.argv[1]) ), MyHandler );
httpd.serve_forever();
