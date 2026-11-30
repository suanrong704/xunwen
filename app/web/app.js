const statusNode = document.querySelector("#service-status");

fetch("/health")
  .then((response) => {
    if (!response.ok) {
      throw new Error("health request failed");
    }
    return response.json();
  })
  .then((data) => {
    statusNode.textContent = `本地服务可用，版本 ${data.version}`;
  })
  .catch(() => {
    statusNode.textContent = "本地服务暂不可用。";
  });
