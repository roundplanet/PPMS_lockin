# PPMS Lock-in

A PyQt6 application which reads out one or more Zurich Instruments MFLI lock-in amplifiers
together with a Quantum Design PPMS/DynaCool and writes the data to MultiVu `.dat` files, so
that they can be plotted live in MultiVu.

- Any readable node of the MFLI can be logged, including single fields of composite samples
  (e.g. `x`, `y`, `frequency` of a demodulator) and the computed polar amplitude and phase.
- Each row contains the mean over one sampling interval, optionally with the standard deviation
  and the number of samples.
- Temperature and field of the PPMS are added to every row.
- Setting values (e.g. the time constant) and custom notes can be written once into the file
  header.
- The application can follow a running MultiVu sequence and switch to a new file whenever the
  sequence reaches a `REM CHANGE_PREFIX <prefix>` remark.
- The complete configuration can be saved to and loaded from a session file (`.json`).

## Requirements

- Windows PC on which **MultiVu** is running. The application starts a local
  [MultiPyVu](https://pypi.org/project/MultiPyVu/) server to read temperature and field.
- A running **LabOne Data Server** for every MFLI (default port 8004). It can run on the MFLI
  itself or on another PC.
- Python ≥ 3.10 (developed and tested with Python 3.14) and the packages in
  [requirements.txt](requirements.txt).

## Installation

```powershell
conda create -n ppms_lockin python=3.14
conda activate ppms_lockin
pip install -r requirements.txt
```

## Starting the application

Run `main.py` from the repository root:

```powershell
python main.py
```

## Usage

### 1. Connect to the data servers

Each tab in the *DAQ servers* area corresponds to one data server (usually one MFLI). Add more
tabs with *add DAQ server*. Double click a tab to rename it. Enter *host* and *port* and click
*connect*.

### 2. Select the nodes

*configure nodes* opens a tree with all readable nodes of the data server:

- Tick a node in the first column to log it continuously (*Streaming* table).
- Additionally tick *Only in header* to save its value only once in the file header (e.g.
  settings such as the time constant). Fields of composite nodes and the polar nodes can't be
  saved in the header.
- The custom nodes `.../sample/polar_amplitude` and `.../sample/polar_phase` contain
  `sqrt(x² + y²)` and `arctan2(y, x)` in degrees of each demodulator.

In the *Streaming* table you can give every node a custom column name and choose whether the
standard deviation (*save std. dev.*) and the number of samples (*save len*) should also be
saved. The order of the rows (drag the row header) defines the order of the columns.

In the *Info* table you can enter any name/value pairs (e.g. sample name, operator), which are
written into the file header.

### 3. Configuration

- *temperature*, *field*: add the PPMS temperature and field to every row.
- *rotator position*: not implemented yet, so the option is disabled.
- *sampling rate*: the length of one interval in seconds (0.01 s to 5 s). The MFLI is polled for
  this time and the mean of all received samples is written as one row.

### 4. Filename

The file of each DAQ server tab is saved as

```text
<save folder>/<filename prefix>_<filename suffix>.dat
```

The *filename prefix* and *save folder* are shared by all tabs, the *filename suffix* is set per
tab. If the file already exists, a number is appended (`..._0000.dat`, `..._0001.dat`, ...), so
no data is ever overwritten.

### 5. Measurement modes

- **Single measurement**: tick *single measurement*, then *start*. The measurement runs until you
  click *abort*.
- **Sequence mode**: select the MultiVu sequence (`.seq`) and the MultiVu logfile (`.dat`) that
  MultiVu is currently writing. The logfile must record the sequence status (column
  `Seq Stat ()`). Start the measurement, then start the sequence in MultiVu. The application:
  - switches to a new file with a new prefix when the sequence reaches the next command after a
    remark `CHANGE_PREFIX <prefix>`. In the `.seq` file it appears as the line
    `REM CHANGE_PREFIX <prefix>`; the prefix must not contain spaces.
  - aborts the measurement automatically when the sequence has finished.

*pause* stops writing rows until you click *continue*.

### 6. Sessions

*session → save* stores all settings (filenames, data servers, selected nodes, column names, info
entries) in a `.json` file. *session → load* restores them and reconnects to the data servers
which were connected when the session was saved.

## Output format

The files are standard MultiVu `.dat` files written with MultiPyVu:

- The header contains the filename as title, then one `INFO, <name>, <value>` line per *Info*
  entry and per *Only in header* node.
- The data columns are `Temperature [K]`, `Field [Oe]` (if selected) and one column per streaming
  node, named after its custom name (pre-filled with the node path). Standard deviation and
  number of samples are saved in additional columns with the suffix ` [std]` / ` [len]`.

## Project structure

```text
main.py                  start of the application
src/
  data/                  MFLI node model and data handling
    mfli_node_info.py        raw information of a data server node (listNodesJSON)
    mfli_abstract_node.py    base class of all nodes that can be logged
    mfli_leaf_node.py        simple nodes and single fields of composite nodes
    mfli_demod_polar_*.py    custom nodes: polar amplitude and phase of a demodulator
    mfli_node_container.py   holds all nodes of one data server
    mfli_data_interpreter.py turns a poll result into one value per node (mean, std, len)
    multi_vu_data_file_handler.py  creates the .dat file and writes the rows
    type_fields.json         fields of the composite node types (e.g. ZIDemodSample)
  gui/                   PyQt6 widgets; layouts in gui/ui-files/*.ui (Qt Designer)
  session/               dataclasses to save/load a session as JSON
  threads/               worker threads
    ppms_status_thread.py        polls temperature and field via MultiPyVu
    ppms_measurement_thread.py   polls one data server and writes its .dat file
    ppms_measurement_container_thread.py  starts/pauses/stops all measurement threads
    monitor_sequence_thread.py   follows the MultiVu logfile in sequence mode
  utils/
    update_type_fields.py   adds new composite types to type_fields.json
```

### Threads

When a measurement starts, a `PPMSMeasurementContainerThread` starts one `PPMSStatusThread` and
one `PPMSMeasurementThread` per connected data server. In sequence mode a
`MonitorSequenceThread` follows the logfile. Worker threads never change the GUI directly: the
monitor thread emits the main window signals `abort_requested` and `prefix_change_requested`,
which Qt handles in the GUI thread.

## Adding a custom node

A custom node computes a new value from other nodes (like the polar amplitude from `x` and `y`):

1. Subclass `MFLIAbstractNode` (see `mfli_demod_polar_amplitude_node.py` as an example) and
   implement `populate_container`, `paths`, `paths_subscribable`, `path_sort_key` (unique),
   `node_type`, `node_type_casting`, `properties`, `unit`, `description`, `readable` and
   `extract_output`. Override `compute_mean` / `compute_std` if the plain mean and standard
   deviation are not suitable (e.g. for angles).
2. Call `YourNode.populate_container(self)` in `MFLINodeContainer.fill`.
3. If the node can't be saved in the header, add its `node_type` to the check in
   `HeaderBoxDelegate.initStyleOption`.

## Unknown composite types

Composite node types (e.g. `ZIDemodSample`) are split into their fields according to
`src/data/type_fields.json`. If the application prints `Don't know the data-type: ...`, enable
the corresponding source on the device and run

```powershell
python src/utils/update_type_fields.py --device dev1234
```

It only adds new types and never changes existing entries (`--dry-run` shows the result
without writing).

## Known limitations

- The rotator position is not read yet. The option is disabled in the GUI.
- MultiVu itself can't be controlled. Sequences are only monitored.
