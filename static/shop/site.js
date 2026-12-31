document.querySelectorAll(".add-form").forEach(form => {
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const button = form.querySelector("button");
    button.disabled = true;
    try {
      const response = await fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: {"X-Requested-With": "XMLHttpRequest"}
      });
      if (!response.headers.get("content-type")?.includes("application/json")) throw new Error("Request failed");
      const result = await response.json();
      document.getElementById("cart-count").textContent = result.count;
      const toast = document.getElementById("toast");
      toast.textContent = result.message;
      toast.classList.add("visible");
      clearTimeout(window.toastTimer);
      window.toastTimer = setTimeout(() => toast.classList.remove("visible"), 3000);
    } catch {
      form.submit();
    } finally {
      button.disabled = false;
    }
  });
});
