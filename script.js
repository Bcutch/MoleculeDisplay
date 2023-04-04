$(document).ready( 
    
    function()
    {
  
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
            },
            function( data, status ) {
              alert( "Data: " + data + "\nStatus: " + status );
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
            },
            function( data, status ) {
              alert( "Data: " + data + "\nStatus: " + status );
            }
          )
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