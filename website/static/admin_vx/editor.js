document.addEventListener('DOMContentLoaded', function () {
  tinymce.init({
    selector: 'textarea.vx-rich', license_key: 'gpl', height: 380, menubar: false, branding: false, promotion: false,
    plugins: 'lists link table code', toolbar: 'undo redo | blocks | bold italic underline | bullist numlist | alignleft aligncenter alignright | link table | removeformat code',
    block_formats: 'Text=p; Heading 2=h2; Heading 3=h3; Heading 4=h4', convert_urls: false, entity_encoding: 'raw'
  });
});
