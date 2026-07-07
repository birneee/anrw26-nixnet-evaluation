{
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-parts.url = "github:hercules-ci/flake-parts";
    nixnet.url = "github:birneee/nixnet";
  };
  outputs =
    inputs@{ flake-parts, nixpkgs, ... }:
    flake-parts.lib.mkFlake { inherit inputs; } {
      systems = [
        "x86_64-linux"
        "aarch64-linux"
      ];
      perSystem =
        {
          pkgs,
          inputs',
          lib,
          ...
        }:
        let
          ns = [ 0 1 2 4 8 16 32 64 128 256 512 ];
          mkExperiment =
            N:
            let
              nodeIndices = lib.range 1 N;
            in
            inputs'.nixnet.legacyPackages.mkExperiment {
              name = "n${toString N}";
              workDir = null;
              nodes = lib.listToAttrs (
                map (i: {
                  name = "node${toString i}";
                  value = {
                    networking.interfaces."veth${toString i}".ipv4.addresses = [
                      {
                        address = "10.0.${toString (i / 256)}.${toString (i - (i / 256) * 256)}";
                        prefixLength = 16;
                      }
                    ];
                  };
                }) nodeIndices
              );
              bridges = [ "br0" ];
              veths = lib.listToAttrs (
                map (i: {
                  name = "veth${toString i}";
                  value = {
                    a.node = "node${toString i}";
                    b.node = "br0";
                  };
                }) nodeIndices
              );
            };
        in
        {
          packages = lib.listToAttrs (
            map (N: {
              name = "n${toString N}";
              value = mkExperiment N;
            }) ns
          );
        };
    };
}
