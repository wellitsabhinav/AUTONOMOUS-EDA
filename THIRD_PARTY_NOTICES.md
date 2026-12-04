# Third-party notices

The [Apache-2.0 project license](LICENSE) applies to original AUTONOMOUS-EDA
code and documentation. Third-party projects and technology collateral carry
their upstream terms and notices. The build installs Python extras from their
package distributions. Physical experiments invoke tools and use collateral
from the pinned ORFS image. The Python package distributes the orchestration
code and Studio frontend.

## Native tools, designs and technology

| Component | License and scope |
| --- | --- |
| OpenROAD Flow Scripts | BSD-3-Clause for its build and run scripts. Its tools, platforms and designs carry individual terms. [ORFS terms](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/blob/23341145f0fc92a522de26d5244a4a0013818f97/LICENSE_BUILD_RUN_SCRIPTS) |
| OpenROAD and its RAM generator | BSD-3-Clause. Tool subcomponents can carry additional notices. [OpenROAD license](https://github.com/The-OpenROAD-Project/OpenROAD/blob/master/LICENSE) |
| OpenSTA | GNU GPL version 3. [OpenSTA license](https://github.com/The-OpenROAD-Project/OpenSTA/blob/master/LICENSE) |
| Yosys | ISC for the core project. [Yosys copying terms](https://github.com/YosysHQ/yosys/blob/main/COPYING) |
| Icarus Verilog | GNU GPL version 2 terms in the upstream distribution. [Icarus copying terms](https://github.com/steveicarus/iverilog/blob/master/COPYING) |
| KLayout | GPL-2.0-or-later, with the project's stated exception for Ruby and Python scripts. [KLayout terms](https://www.klayout.de/license.html) |
| SkyWater SKY130 PDK | Apache-2.0 for the upstream PDK. Use the notices for the exact library and macro views in the image. [SkyWater license](https://github.com/google/skywater-pdk/blob/main/LICENSE) |
| Ibex and OpenTitan RTL | Apache-2.0. Resolve RTL from the pinned tool image or documented native source revision. [Ibex license](https://github.com/lowRISC/ibex/blob/master/LICENSE) · [OpenTitan license](https://github.com/lowRISC/opentitan/blob/master/LICENSE) |
| Evaluated memory alternatives | AUCOHL DFFRAM and the VLSIDA Sky130 SRAM macro repository use Apache-2.0. The OpenRAM compiler and SRAM22 macro repository use BSD-3-Clause. [DFFRAM](https://github.com/AUCOHL/DFFRAM) · [VLSIDA macros](https://github.com/VLSIDA/sky130_sram_macros) · [OpenRAM compiler](https://github.com/VLSIDA/OpenRAM) · [SRAM22 macros](https://github.com/ucb-substrate/sram22_sky130_macros) |
| Local Qwen model | The optional Qwen2.5-0.5B-Instruct model declares Apache-2.0. The weights come from the operator's model environment. [Model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) |
| llama.cpp | MIT for the optional loopback inference runtime. [llama.cpp license](https://github.com/ggml-org/llama.cpp/blob/master/LICENSE) |

## Direct Python packages

Package versions are pinned in [pyproject.toml](pyproject.toml). Use each
installed distribution's metadata and license files for exact bundled
component terms.

| Package or group | Declared license information |
| --- | --- |
| setuptools, Ruff, mypy, pytest, MCP SDK and ONNX Runtime | MIT |
| NumPy | BSD-3-Clause plus the licenses of components bundled in the selected wheel |
| Hugging Face Tokenizers | Apache-2.0 |
| Matplotlib | Matplotlib's PSF-derived license. [License and bundled terms](https://matplotlib.org/stable/project/license.html) |
| Pillow | MIT-CMU for the package, with separate notices in its distribution |

Native illustrations and plots identify their inputs and renderers in the
adjacent provenance records. The corresponding design, model and tool licenses
are available from the source projects above.
