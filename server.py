from http.server import HTTPServer, BaseHTTPRequestHandler

import sys
import urllib
import sqlite3
import MolDisplay
import molsql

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
            for i in range(0,4):    # skip 4 lines
                string = next(self.rfile);

            db.add_molecule('Name', self.rfile )

            message = "sdf file uploaded to database"

            self.send_response( 200 ); # OK
            self.send_header( "Content-type", "text/plain" )
            self.send_header( "Content-length", len(message) )
            self.end_headers()

            self.wfile.write( bytes( message, "utf-8" ) )
            
            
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
            db['Elements'] = ( 1, 'H', 'Hydrogen', 'FFFFFF', '050505', '020202', 25 )
            db['Elements'] = ( 6, 'C', 'Carbon', '808080', '010101', '000000', 40 )
            db['Elements'] = ( 7, 'N', 'Nitrogen', '0000FF', '000005', '000002', 40 )
            db['Elements'] = ( 8, 'O', 'Oxygen', 'FF0000', '050000', '020000', 40 )
    
            db.create_tables()
    
            fp = open( 'water3D-structure-CT1000292221.sdf' )
            db.add_molecule( 'Water', fp )
    
            fp = open( 'caffeine-3D-structure-CT1001987571.sdf' )
            db.add_molecule( 'Caffeine', fp )
    
            fp = open( 'CID_31260.sdf' )
            db.add_molecule( 'Isopentanol', fp )
    
            mol = db.load_mol('Water')
    
            MolDisplay.radius = db.radius();
            MolDisplay.element_name = db.element_name();
            MolDisplay.header += db.radial_gradients();
    
            for molecule in [ 'Water', 'Caffeine', 'Isopentanol' ]:
                mol = db.load_mol( molecule );
                mol.sort();
                fp = open( molecule + ".svg", "w" );
                fp.write( mol.svg() );
                fp.close(); 
            
            dict = db.get_mol()
            
            print(dict)
            
            message = "Upload"
            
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
        
page_end = """</ul>
        <p><a href="home.html">back</a></p>
    </body>
</html>
"""

httpd = HTTPServer( ( 'localhost', int(sys.argv[1]) ), MyHandler );
httpd.serve_forever();
