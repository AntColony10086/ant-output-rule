# Validate the files used for discovery. Run from the repository root.
require "yaml"

def mapping(text, source)
  stream = YAML.parse_stream(text)
  abort "#{source} must contain one YAML document" unless stream.children.one?
  # A YAML loader may silently keep the last value of a repeated setting.
  stream.each do |node|
    next unless node.mapping?
    keys = node.children.each_slice(2).map do |key, setting|
      abort "Expected a string key in #{source}" unless key.scalar?
      if %w[disable-model-invocation allow_implicit_invocation].include?(key.value)
        # Use plain booleans that both YAML 1.1 and 1.2 readers understand.
        unless setting.scalar? && setting.plain && %w[true false].include?(setting.value)
          abort "Use true or false for #{key.value}"
        end
      end
      key.value
    end
    abort "Repeated YAML key in #{source}" unless keys.uniq == keys
  end
  value = YAML.safe_load(text)
  abort "Expected a mapping in #{source}" unless value.is_a?(Hash)
  value
end

skill = File.read("SKILL.md", encoding: "UTF-8").gsub("\r\n", "\n")
parts = skill.match(/\A---\n(.+?)\n---\n(.*)\z/m)
abort "Missing or incomplete frontmatter" unless parts
header = mapping(parts[1], "SKILL.md")
body = parts[2].gsub(/<!--.*?-->/m, "").gsub(/^#+ .*/, "")
abort "Missing skill instructions" unless body.match?(/[[:alpha:]]/)
abort "Unexpected skill name" unless header["name"] == "ant-output-rule"
description = header["description"]
unless description.is_a?(String) && (1..1024).cover?(description.length) && !description.strip.empty?
  abort "Expected a nonempty skill description of at most 1024 characters"
end

abort "Check Pi and Claude Code activation" unless header["disable-model-invocation"] == true
codex = mapping(File.read("agents/openai.yaml", encoding: "UTF-8"), "agents/openai.yaml")
abort "Check Codex activation" unless codex.dig("policy", "allow_implicit_invocation") == false
