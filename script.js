$(document).ready( 
    
    function()
    {
      let stuff = ""
      
      $("#rotate").click(
        function()
        {
          $.post("/rotate",
            {
              mol: $("#mol").val(),
              xyz_select: $("#xyz_select").val(),
              deg: $("#deg").val()
            }
          ).done(
            function(data) {
              $('#svg_box').html(data)
            }
          ).fail(
            function() {
              alert('Incorrect molecule name')
            }
          )
        }
      )
      $("#add").click(
        function()
        {
          $.post("/element_add",
            {
              eNum: $("#eNum").val(),	
              eCode: $("#eCode").val(),	
              eName: $("#eName").val(),	
              eCol1: $("#eCol1").val(),	
              eCol2: $("#eCol2").val(),	
              eCol3: $("#eCol3").val(),	
              eRad: $("#eRad").val()
            }
          ).done(
            function( data, status ) {
              alert( "Data: " + data + "\nStatus: " + status );
            }
          ).fail(
            function(data, status) {
              alert("Error: Element code or name already exists in database.\nStatus: " + status );
            }
          )
        }
      )
      $("#rem").click(
        function()
        {
          $.post("/element_rem",
            {
              eRem: $("#eRem").val()
            }
          ).done(
            function( data, status ) {
              alert( "Data: " + data + "\nStatus: " + status );
            }
          ).fail(
            function(data, status) {
              alert("Error: Element doesn't exist.\nStatus: " + status );
            }
          )
        }
      )
      $('#fform').done(
        function( data, status ) {
          alert( "Upload successful.\nStatus: " + status );
        }
      ).fail(
        function(data, status) {
          alert("File isn't .sdf or name already exists.\nStatus: " + status );
        }
      )
      
      $("#tester").click(
        function()
        {
          $.post("/test",
            {
              data: 'hi'
            },
            function( data, status ) {
              alert( "Data: " + data + "\nStatus: " + status );
            }
          )
        }
      )
      $("#temp").click(
        function()
        {
          $.post("/temp",
            {
              data: 'hi'
            },
            function( data, status ) {
              alert( "Data: " + data + "\nStatus: " + status );
            }
          )
        }
      )
    }
  )