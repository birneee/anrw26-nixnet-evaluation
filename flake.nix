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
      devShells = forAllSystems (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
        in
        {
          default = pkgs.mkShell {
            buildInputs = with pkgs; [
              gnumake
              (python3.withPackages (
                python-pkgs: with python-pkgs; [
                  ipympl
                  ipywidgets
                  matplotlib
                  notebook
                  pandas
                ]
              ))
            ];
          };
        }
      );
    };
}
