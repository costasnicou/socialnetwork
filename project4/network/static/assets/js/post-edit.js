document.addEventListener('DOMContentLoaded', function () {
    const editBtns = document.querySelectorAll('.edit_btn');

    editBtns.forEach(editBtn => {
        editBtn.onclick = function () {
            const id = editBtn.getAttribute("id");
            const editForms = document.querySelectorAll('.edit-post-form');
            const editForm = document.querySelector(`#edit-form-${id}`);
            const allPosts = document.querySelectorAll('.post');
            const post = document.querySelector(`#post-${id}`);
           
            // editForms.classList.add("hidden");       
            editForms.forEach(hideeditForm=>{
        
                hideeditForm.classList.add('hidden');
                    

            });

            allPosts.forEach(hidepost=>{
        
                hidepost.classList.remove('hidden');
                    

            });
            
        
            post.classList.add('hidden');
        
            editForm.classList.remove('hidden');

          
          
            
        }
    });
});