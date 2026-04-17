from typing import Dict

import hvac


class HashicorpVaultService:
    def __init__(
        self,
        url: str,
        token: str,
        path_to_secrets: str,
        mount_point: str,
        verify: bool = False,
    ):
        self._client = hvac.Client(url=url, verify=verify)
        self._client.sys.read_init_status()
        self._client.token = token
        self._path_to_secrets = path_to_secrets
        self._mount_point = mount_point

    def read_secrets_v2(self):
        return self._client.secrets.kv.v2.read_secret(
            path=self._path_to_secrets, mount_point=self._mount_point
        )["data"]["data"]

    def get_variable(self, variable_name: str) -> str:
        return self.read_secrets_v2()[variable_name]

    def get_all_variables(self) -> Dict[str, str]:
        return self.read_secrets_v2()


if __name__ == "__main__":
    token = "myroot"
    path_to_secrets = "pgp/aiml/dispute"
    mount_point = "secret"
    h = HashicorpVaultService(
        "http://localhost:8200",
        token=token,
        mount_point=mount_point,
        path_to_secrets=path_to_secrets,
    )
    h.get_variable()  # type: ignore[call-arg]
