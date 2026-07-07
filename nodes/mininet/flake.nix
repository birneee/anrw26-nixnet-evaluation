{
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { nixpkgs, ... }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
      ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in
    {
      packages = forAllSystems (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          python = pkgs.python314.withPackages (ps: [
            ps.mininet-python
            ps.packaging
            ps.setuptools
          ]);
        in
        {
          default = pkgs.writeShellApplication {
            name = "setup";
            runtimeInputs = [
              python
              pkgs.mininet
              pkgs.openvswitch
            ];
            text = "python3 ${./setup.py}";
          };
        }
      );
    };
}
