from http.server import HTTPServer, BaseHTTPRequestHandler

import sys
import urllib
import sqlite3
import molsql

public_files = [ '/home.html', '/style.css', '/script.js', '/element.html', '/select.html', '/upload.html']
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
            
        elif self.path == "/test":
            dict = db.element_name()
            
            message = "Print?"
            
            print(dict)
            
            self.send_response( 200 )
            self.send_header( "Content-type", "text/plain" )
            self.send_header( "Content-length", len(message) )
            self.end_headers()

            self.wfile.write( bytes( message, "utf-8" ) )



home_page = """
<html>
    <head>
        <title> File Upload </title>
    </head>
    <body>
        <h1> File Upload </h1>
        <form action="molecule" enctype="multipart/form-data" method="post">
            <p>
                <input type="file" id="sdf_file" name="filename"/>
            </p>
            <p>
                <input type="submit" value="Upload"/>
            </p>
        </form>
    </body>
</html>
"""

mole = """<svg version="1.1" width="1000" height="1000" xmlns="http://www.w3.org/2000/svg">
 <radialGradient id="Hydrogen" cx="-50%" cy="-50%" r="220%" fx="20%" fy="20%">
  <stop offset="0%" stop-color="#FFFFFF"/>
  <stop offset="50%" stop-color="#050505"/>
  <stop offset="100%" stop-color="#020202"/>
 </radialGradient>
 <radialGradient id="Carbon" cx="-50%" cy="-50%" r="220%" fx="20%" fy="20%">
  <stop offset="0%" stop-color="#808080"/>
  <stop offset="50%" stop-color="#010101"/>
  <stop offset="100%" stop-color="#000000"/>
 </radialGradient>
 <radialGradient id="Nitrogen" cx="-50%" cy="-50%" r="220%" fx="20%" fy="20%">
  <stop offset="0%" stop-color="#0000FF"/>
  <stop offset="50%" stop-color="#000005"/>
  <stop offset="100%" stop-color="#000002"/>
 </radialGradient>
 <radialGradient id="Oxygen" cx="-50%" cy="-50%" r="220%" fx="20%" fy="20%">
  <stop offset="0%" stop-color="#FF0000"/>
  <stop offset="50%" stop-color="#050000"/>
  <stop offset="100%" stop-color="#020000"/>
 </radialGradient> <circle cx="586.69" cy="636.81" r="25" fill="url(#Hydrogen)"/>
 <circle cx="500.21" cy="499.59" r="25" fill="url(#Hydrogen)"/>
 <polygon points="503.09,605.36 494.71,587.20 582.50,627.73 590.88,645.89" fill="green"/>
 <polygon points="510.21,499.45 490.21,499.73 488.90,596.42 508.90,596.14" fill="green"/>
 <circle cx="498.90" cy="596.28" r="40" fill="url(#Oxygen)"/>
</svg>"""

httpd = HTTPServer( ( 'localhost', int(sys.argv[1]) ), MyHandler );
httpd.serve_forever();
