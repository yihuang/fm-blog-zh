{
  description = "形式化笔记 — Jekyll blog";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      systems = [
        "aarch64-darwin"
        "x86_64-darwin"
        "aarch64-linux"
        "x86_64-linux"
      ];
      eachSystem = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      devShells = eachSystem (pkgs: {
        default = pkgs.mkShell {
          packages = [
            # Ruby 3.4 ships bundler 2.4.22, the version in Gemfile.lock.
            # Gemfile pins jekyll 3.10 to match GitHub Pages' build image.
            pkgs.ruby_3_4
          ];

          shellHook = ''
            # Gems live in ./vendor/bundle (see .bundle/config), so keep bundler
            # away from the user gem dir and make `jekyll` mean `bundle exec jekyll`.
            export BUNDLE_PATH="vendor/bundle"
            # nixpkgs' ruby re-registers some Gem::Platform constants while loading
            # bundler, which prints ~10 harmless "already initialized constant"
            # warnings on every command. Silence them.
            export RUBYOPT="''${RUBYOPT:-} -W0"
            jekyll() { bundle exec jekyll "$@"; }
            export -f jekyll 2>/dev/null || true

            if [ ! -d vendor/bundle ]; then
              echo "Run \`bundle install\` once before building." >&2
            fi
          '';
        };
      });
    };
}
