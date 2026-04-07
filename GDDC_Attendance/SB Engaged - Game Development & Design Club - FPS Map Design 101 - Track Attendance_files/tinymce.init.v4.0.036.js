$(function() {
    var n = function(n) {
        var t = "",
            r = n.getElement(),
            i;
        if ($(r).hasClass("totalCount") && (i = r.getAttribute("data-limit"), i)) n.on("keydown", function(r) {
            t = n.getContent().replace(/(< ([^>]+)<)/g, "").replace(/\s+/g, " ");
            t = t.replace(/^\s\s*/, "").replace(/\s\s*$/, "");
            var u = document.getElementById("characterCount");
            return u && (u.innerHTML = i - t.length), t.length >= i && r.keyCode != 8 ? !1 : void 0
        })
    };
    tinymce.init({
        selector: "textarea.richTextArea",
        menubar: !1,
        browser_spellcheck: !0,
        statusbar: !1,
        relative_urls: !1,
        remove_script_host: !1,
        plugins: "link paste",
        toolbar: "undo redo | bold italic underline | cut copy paste | alignleft aligncenter alignright | bullist numlist | link unlink",
        setup: n
    });
    tinymce.init({
        selector: "textarea.richTextAreaWithImage",
        menubar: !1,
        browser_spellcheck: !0,
        statusbar: !1,
        relative_urls: !1,
        remove_script_host: !1,
        plugins: "link paste image",
        toolbar: "undo redo | bold italic underline | copy paste | alignleft aligncenter alignright | bullist numlist | link unlink | image",
        setup: n
    });
    $(".totalCount").each(function(n, t) {
        var r = $(t).data("limit").toString(),
            u = $(t).val().length,
            i = document.getElementById("characterCount");
        i && (i.innerHTML = r - u)
    })
})