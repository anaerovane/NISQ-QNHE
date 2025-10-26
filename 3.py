import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit.quantum_info import SparsePauliOp, Statevector, partial_trace, entropy
from qiskit.primitives import Estimator
from scipy.optimize import minimize
import collections
import uuid
import yaml

from qiskit.qasm2 import dumps as qasm2_dumps

class QuantumNeuroHolographicEngine:
    def __init__(self, num_qubits, graph_edges, hardware_topology, p_layers=1):
        self.num_qubits = num_qubits
        self.p_layers = p_layers
        self.graph_edges = graph_edges
        self.hardware_topology = hardware_topology
        self.adjacency_map = self._build_adjacency_map(hardware_topology)
        self.hamiltonian = self._build_problem_hamiltonian(graph_edges)
        self.simulator = AerSimulator(method='statevector')
        self.estimator = Estimator()

        self.adaptive_learning_rate = 0.05
        self.base_spike_threshold = 0.5
        self.dynamic_thresholds = np.full(num_qubits, self.base_spike_threshold)
        self.threshold_decay_rate = 0.8
        self.spike_refractory_increase = 0.4
        self.spike_times = -np.ones(num_qubits)
        
        self.computational_temperature = 1.5 
        self.annealing_rate = 0.9 

        self.history = {"free_energy": [], "energy": [], "entropy": [], "learning_rate": [], "temperature": [], "spike_counts": []}
        self.final_circuit = None

    def _build_adjacency_map(self, topology):
        adj_map = collections.defaultdict(list)
        for u, v in topology:
            adj_map[u].append(v)
            adj_map[v].append(u)
        return adj_map

    def _find_shortest_path(self, start, end):
        if start == end: return [start]
        queue = collections.deque([(start, [start])])
        visited = {start}
        while queue:
            current, path = queue.popleft()
            for neighbor in self.adjacency_map[current]:
                if neighbor == end: return path + [neighbor]
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        return None

    def _apply_gate_with_swaps(self, qc, gate_callable, qubits):
        u, v = qubits
        path = self._find_shortest_path(u, v)
        if path is None: return
        for i in range(len(path) - 1, 0, -1):
            qc.swap(path[i], path[i-1])
        gate_callable(path[0], path[1])
        for i in range(len(path) - 1):
            qc.swap(path[i], path[i+1])

    def _build_problem_hamiltonian(self, graph_edges):
        pauli_list = []
        for i, j in graph_edges:
            pauli_str = ['I'] * self.num_qubits
            pauli_str[i] = 'Z'
            pauli_str[j] = 'Z'
            pauli_list.append(("".join(pauli_str)[::-1], 1.0))
        return SparsePauliOp.from_list(pauli_list)
    
    def _create_neuro_holographic_ansatz(self, betas, gammas):
        qc = QuantumCircuit(self.num_qubits)
        gamma_idx, beta_idx = 0, 0
        
        for p in range(self.p_layers):
            for i in range(self.num_qubits // 2):
                q1, q2 = 2*i, 2*i + 1
                self._apply_gate_with_swaps(qc, lambda u, v: qc.rzz(gammas[gamma_idx], u, v), (q1, q2))
                gamma_idx = (gamma_idx + 1) % len(gammas)
           
            for i in range(self.num_qubits // 2):
                q1, q2 = 2*i, 2*i + 1
                self._apply_gate_with_swaps(qc, lambda u, v: qc.cx(u, v), (q1, q2))
                qc.ry(gammas[gamma_idx], q1)
                gamma_idx = (gamma_idx + 1) % len(gammas)
                qc.ry(gammas[gamma_idx], q2)
                gamma_idx = (gamma_idx + 1) % len(gammas)
            
            qc.barrier()
            
            for j in range(self.num_qubits):
                qc.rx(2 * betas[beta_idx], j)
            beta_idx += 1
            qc.barrier()
            
        return qc

    def _create_objective_function(self, initial_circuit, T):
       
        def objective_function(params):
            betas = params[:self.p_layers]
            gammas = params[self.p_layers:]
            
            vqc = initial_circuit.compose(self._create_neuro_holographic_ansatz(betas, gammas))
            
            job_E = self.estimator.run([vqc], [self.hamiltonian])
            energy = np.real(job_E.result().values[0])
            
            state = Statevector(vqc)
            entropy_val = entropy(partial_trace(state, list(range(self.num_qubits // 2))))
            
            free_energy = energy - T * entropy_val
            return free_energy
            
        return objective_function

    def spiking_and_learning_layer(self, state_circuit, betas, gammas, time_step):
        
        vqc = state_circuit.compose(self._create_neuro_holographic_ansatz(betas, gammas))
        vqc.measure_all()
        transpiled_circuit = transpile(vqc, self.simulator)
        job = self.simulator.run(transpiled_circuit, shots=2048)
        counts = job.result().get_counts()
        
        num_spikes_this_step = 0
        spiked_neurons_this_step = []
        for i in range(self.num_qubits):
            prob_1 = sum(v for k, v in counts.items() if k[self.num_qubits - 1 - i] == '1') / 2048
            if prob_1 > self.dynamic_thresholds[i]:
                print(f"  > 量子神经元 {i} 发生脉冲! (概率: {prob_1:.2f} > 阈值: {self.dynamic_thresholds[i]:.2f})")
                self.spike_times[i] = time_step
                spiked_neurons_this_step.append(i)
                num_spikes_this_step += 1
                self.dynamic_thresholds[i] += self.spike_refractory_increase
        self.history["spike_counts"].append(num_spikes_this_step)
        
        new_gammas = np.copy(gammas)
        gamma_map_indices = {tuple(sorted(edge)): i for i, edge in enumerate(self.graph_edges)}
        for u, v in self.graph_edges:
            if u in spiked_neurons_this_step and v in spiked_neurons_this_step:
                time_diff = self.spike_times[u] - self.spike_times[v]
                if time_diff != 0:
                    delta_gamma = np.exp(-abs(time_diff)) * (1 if time_diff < 0 else -1.1)
                    new_gammas += self.adaptive_learning_rate * delta_gamma
        
        self.dynamic_thresholds = self.base_spike_threshold + \
            (self.dynamic_thresholds - self.base_spike_threshold) * self.threshold_decay_rate
        return betas, np.clip(new_gammas, 0, 2*np.pi)

    def run_simulation(self, num_time_steps=10, optimizer_max_iter=15):
        current_state_circuit = QuantumCircuit(self.num_qubits)
        current_state_circuit.h(range(self.num_qubits))
        current_state_circuit.barrier()
        
        num_gamma_params = 3 * (self.num_qubits // 2) * self.p_layers # 与Ansatz匹配
        betas = np.random.rand(self.p_layers) * np.pi
        gammas = np.random.rand(num_gamma_params) * (2*np.pi)
        
        for t in range(num_time_steps):
            print(f"\n--- 时间步长 {t+1}/{num_time_steps} | 计算温度 T = {self.computational_temperature:.3f} ---")
            
            objective_func = self._create_objective_function(current_state_circuit, self.computational_temperature)
            
            current_params = np.concatenate((betas, gammas))
            opt_result = minimize(objective_func, current_params, method="COBYLA", options={'maxiter': optimizer_max_iter})
            
            self.history["free_energy"].append(opt_result.fun)
            print(f"  > 经典优化完成。最低自由能: {opt_result.fun:.4f}")
            
            betas, gammas = opt_result.x[:self.p_layers], opt_result.x[self.p_layers:]
            betas, gammas = self.spiking_and_learning_layer(current_state_circuit, betas, gammas, t)
            self.computational_temperature *= self.annealing_rate
            self.history["temperature"].append(self.computational_temperature)
            evolution_this_step = self._create_neuro_holographic_ansatz(betas, gammas)
            current_state_circuit = current_state_circuit.compose(evolution_this_step)
        
        self.final_circuit = current_state_circuit
        return self._get_final_results()

    def _get_final_results(self, shots=4096):
        if self.final_circuit is None: raise ValueError("最终线路未生成。")
        circuit_to_measure = self.final_circuit.copy()
        circuit_to_measure.measure_all()
        ideal_sim = AerSimulator()
        transpiled_circuit = transpile(circuit_to_measure, ideal_sim)
        job = ideal_sim.run(transpiled_circuit, shots=shots)
        return job.result().get_counts()

    def _convert_circuit_to_yaml(self, circuit):
        steps_data = []
        for i, instruction in enumerate(circuit.data):
            op, qargs, cargs = instruction.operation, instruction.qubits, instruction.clbits
            gate_data = {
                'name': op.name,
                'targets': [circuit.qubits.index(q) for q in qargs]
            }
            if op.params: gate_data['theta'] = op.params[0]
            if op.name == 'measure': gate_data['bit'] = circuit.clbits.index(cargs[0])
            steps_data.append({'index': i, 'gates': [gate_data]})
            
        yaml_data = {
            'version': '1.1', 'circuitType': 'simple', 'computerType': 10,
            'instanceId': str(uuid.uuid4()), 'measurePosition': list(range(self.num_qubits)),
            'projectName': 'Neuro-Holographic Engine Task', 'quantumNum': self.num_qubits,
            'steps': steps_data
        }
        return yaml.dump(yaml_data, sort_keys=False, indent=2, default_flow_style=False)

    def export_outputs(self):
        if self.final_circuit is None: raise ValueError("最终线路未生成。")
        qasm_circuit = self.final_circuit.copy()
        qasm_circuit.measure_all()
        
        qasm_string = qasm2_dumps(qasm_circuit)
        print(qasm_string)

        yaml_string = self._convert_circuit_to_yaml(self.final_circuit)
        print(yaml_string)
        return qasm_string, yaml_string

if __name__ == '__main__':
    NUM_QUBITS = 4
    GRAPH_EDGES = [(0, 1), (0, 2), (1, 3), (2, 3)]
    HARDWARE_TOPOLOGY = [(0, 1), (1, 2), (2, 3)] 
    
    qnhe = QuantumNeuroHolographicEngine(
        num_qubits=NUM_QUBITS,
        graph_edges=GRAPH_EDGES,
        hardware_topology=HARDWARE_TOPOLOGY,
        p_layers=2 
    )
    
    final_counts = qnhe.run_simulation(num_time_steps=30, optimizer_max_iter=15)
    sorted_counts = sorted(final_counts.items(), key=lambda item: item[1], reverse=True)
    print(dict(sorted_counts[:10]))
    
    qnhe.export_outputs()