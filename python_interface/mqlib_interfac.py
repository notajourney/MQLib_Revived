"""
Created: 11.05.2026::15:24

#----------------------------------------
About:
This file is temporary, and its functions should be later assimilated
in the existing project modules.

#----------------------------------------
Purpose:
To provide a python-cpp bridge between Q_Opt and MQLib project.
Note MQLib is a CPP library that is completely external to the Q_Opt project,
there for we combine the 'subprocess' python module - together with fileIO in order
to probvide THIS project the ability to remotely operate the MQLib and collect its various results.

#----------------------------------------
The bridging sketch:
Q_Opt --> param-construction-->subprocess -->MQLib --> system file/stdout --> Q_Opt  --> reading results.

#----------------------------------------
The services we provide here [COMPLETE THIS]:
1. Preparing instances as MQLib reqires
2. Listing MQLib heuristics
3. Running a given heuristic on a given instance
4. Obtaining instance's full metric profile
5. Predicting the best heuristic for an instance (hyper-heuristic)
6. Determining heuristics run-configuration (time-limit, seed, etc.)
7. More?

#----------------------------------------
Structure of the code:
We first define various function that implement the service-protocol, then
we wrap the entire logic in a python object which is expected to be imported by the user.
The expected user of this script is the 'Benchmarking-Scripts' that wish to access the MQLib work.


#----------------------------------------
Assumptions of this script:
1. This script runs on Linux system
2. The sytem has the MQLib project pre-installed and running
3. The script KNOWS the exact path to the main-MQLib execuatable
4. The user has the correct run-permission for the mQLib executable
5. we assume mqlib working direcory is the parent dir of mqlib exec file ! 
   mqlib needs to opreate relative to its working directory, which is not the case with python.subprocess() call,  which defaults to cwd = 'project-root'


#----------------------------------------
MQLib CLI:
I paste the direct MQLib C++ command line arguments here, because it helps
in understanding what the pythonic code tries to achieve

```bash

            MQLib: Library of Max-Cut and QUBO heuristics

            USAGE: 
            # Run Max-Cut or QUBO heuristic
            ./bin/MQlib -h heur_code | -hh -fM maxcut_file [-nv] [-ps] [-q | -r runtime_limit] [-s SEED]
            ./bin/MQlib -h heur_code | -hh -fQ qubo_file [-nv] [-ps] [-q | -r runtime_limit] [-s SEED]

            # Compute metrics for an input file
            ./bin/MQlib -fM maxcut_file [-mh] [-m]
            ./bin/MQlib -fQ qubo_file [-mh] [-m]

            # List the available heuristics.
            ./bin/MQlib -l

            OPTIONS:

            -fM, --fileMaxCut ARG   Filename for Max-Cut problem instance.
            -fQ, --fileQUBO ARG     Filename for QUBO problem instance.
            -h, --heuristic ARG     Heuristic code.
            -hh, --hyperheuristic   Use the Max-Cut hyper-heuristic
            -l, --listHeuristics    List all heuristic codes and brief descriptions
            -m, --metrics           Output problem instance statistics.
            -mh, --metricsHeader    Output header for problem instance statistics
            -nv, --no-validation    No validation (after the run is complete, don't check
                                    the solutions to make sure objectives were reported
                                    accurately).
            -ps, --printSolution    Print solution to screen
            -q, --quick             Fast run (10x faster than full run)
            -r, --runtime ARG       Runtime limit (seconds), or iteration count for baseline
            -s, --seed ARG          Random seed (range 0 to 65535).
            EXAMPLES:

            ./bin/MQlib -h BURER2002 -fM bin/sampleMaxCut.txt -r 10

```

"""
import os
import subprocess
from typing import Union, List, Dict

####----------------------------------------Meta-Parameters----------------------------------------####

MQLIB_EXECUTABLE_PATH = r"/home/usr/cloned_projects/MQLib_Revived/bin/MQLib" # TODO: CHANGE THIS TO YOUR EXEC PATH
MQLIB_WORKING_DIRECTORY =  os.path.dirname(os.path.dirname(MQLIB_EXECUTABLE_PATH)) # Note: we assume mqlib wd is the parent dir of mqlib exec file !

if not MQLIB_EXECUTABLE_PATH:
    raise RuntimeError("To run this module - you currently must provide the MQLib exe path (manually) ")
####----------------------------------------Utility-Funtions---------------------------------------####

def parse_metric_output(_stdout: str):

    metrics: Dict[str, float] ={}
    lines = [ line.strip() for line in _stdout.splitlines() if line.strip() ]
    headers = [header.strip() for header in lines[0].split(',')]
    str_values = [str_value.strip() for str_value in lines[1].split(',')]
    metrics = {header:float(str_value) for header, str_value in zip(headers, str_values)}
    return metrics

def parse_heuristics_list(_stdout: str) -> Dict[str, List[str]]:

    valid_heuristics:Dict[str, List[str]] = {
    "max-cut":[],
    "qubo":   [],
    "all":    []
} # consider adding an entry that includes the descriptions of each heuristic.
    
    # prefix of lines to escape:
    escape_line = [' ', '=', '-']
    h_names = []


    for line in _stdout.splitlines():
        if line =='' or line[0] in escape_line:
            continue
        else:
            h_names.append(line)

    # skippin the first two-descriptive entries, and filling max-cut names (we stop where qubo-names starts)
    h_names = h_names[2::]
    i: int = 0
    qubo_entries_start: str = 'QUBO heuristics'
    while h_names[i] != qubo_entries_start:
        valid_heuristics['max-cut'].append(h_names[i])
        i+=1
    valid_heuristics['qubo'] = h_names[i+1::]
    valid_heuristics['all'] = valid_heuristics['max-cut'] + valid_heuristics['qubo']
    return  valid_heuristics

def parse_hyper_heuristic_output(_stdout: str)->str:
    heuristic_name_entry: str  = _stdout.split(",")[1].strip().split("_")[1].strip()
    return heuristic_name_entry

def parse_heuristic_output(_stdout: str)-> Dict[str, Union[str, float, List]]:

    """
    turning this into dict with meaninful keys:

    10,
    LAGUNA2009HCE,
    "/home/usr/Q_Opt/max_cut/datasets/dim_100_1_of_4_mqlib_40_subset/dim_100_g002296.txt",
    725,
    10.000015,
    [0:5e-06;686:6.4e-05;694:0.000163;701:0.002183;704:0.00221;715:0.016984;716:0.01707;724:0.118584;725:0.118613]




    
    1,BASELINE,"/home/usr/Q_Opt/max_cut/datasets/dim_50_to_70_mqlib_70_subset/dim_50_g000051.txt",2287,8e-06,[0:1e-06;2287:6e-06]

    Solution:
    -1 -1 1 1 -1 1 1 -1 -1 -1 -1 1 -1 -1 -1 -1 -1 -1 1 1 1 1 -1 1 1 -1 -1 1 1 1 1 -1 1 -1 1 -1 1 -1 1 -1 1 -1 1 1 -1 1 -1 -1 1 -1


    """

    heuristic_outputs: List[str] =  _stdout.splitlines()
    run_info:str = heuristic_outputs[0]
    solution_vector:str = heuristic_outputs[3] # "3" because we skipp an empty line, a title line, and land on the vector solution itsetf.

    #procsessing run info:
    lines = run_info.split(",")
    if len(lines) != 6:
        raise ValueError("Check MQLib cpp side returned value - encountered unexpected field/s")
    
    parsed_output = {"run_time":int(lines[0]),
                     "heuristic":lines[1],
                     "f_path":lines[2],
                     "best_f":float(lines[3]),
                     "actual_time":float(lines[4])}
  
    # history-array
    raw_history = lines[-1].translate(str.maketrans('','','[]\n')).split(";") # raw_history = list of "obj_val:time"
    parsed_output["objective_history"] = [float(entry.split(":")[0]) for entry in raw_history]
    parsed_output["time_history"] = [float(entry.split(":")[1]) for entry in raw_history]

    #processing solution vector:
    solution_vector = [int(vector_entry) for vector_entry in solution_vector.split(" ") ]  

    parsed_output["solution"] = solution_vector




    return parsed_output


####----------------------------------------Class-Interface----------------------------------------####

class MQLibInterface:

    def __init__(self, mqlib_exec_path: str = MQLIB_EXECUTABLE_PATH, mqlib_working_dir: str = MQLIB_WORKING_DIRECTORY):

        # For the time being - these extra internal state variables are delibrately ignored
        self.mqlib_executable: str   = mqlib_exec_path
        self.mqlib_working_dir: str  = mqlib_working_dir

        # TODO: later - decide if and how to manage these internal state variables
        self.default_seed: int              = None
        self.default_runtime: int           = None
        self.working_dir: str               = None
        self.known_heuristics: List[str]    = None


        # Executable exitence  and permission:
        if not os.path.isfile(self.mqlib_executable):
            raise FileNotFoundError("unble to locate MQLib excutable")
        if not os.access(self.mqlib_executable, os.X_OK):
            raise RuntimeError("MQLib execuable has no permission to run")
        
        # after having an executable, filling internal state variables:
        self.all_available_heuristics: Dict[str, List[str] ] = self.get_heuristics_namelist() # TODO: implement
        self.max_cut_heuristics: List[str] = self.all_available_heuristics['max-cut'] 
        self.qubo_heuristics: List[str] = self.all_available_heuristics['qubo']
        self.all_heuristics: List[str] = self.max_cut_heuristics + self.qubo_heuristics

    def run_heuristic(  self, 
                        instance_path: str,
                        instance_type: str, 
                        heuristic_name: str, 
                        run_time: Union[int, None] = None, 
                        seed: Union[int, None] = None,
                        strict_match: bool = False
                  )-> None:
        """
        Parameters:
        - instance_path: system path to a file that contains max-cut or qubo under the mqlib convension
        - instnce_type: "M" or "Q", MQLib needs to know if instance is max-cut or qubo
        - heuristic_name : a legal name of MQLib heuristic to run over the instance
        - run_time: (optional) maximum seconds to run the heuristic on the instance
        - seed: (optional) to reproduce a single run (default is random seed)

        - strict match: temporary and internal boolean
        If strict_match is False, any known MQLib heuristic is allowed, even across Max-Cut/QUBO families.
        If strict_match is True, the heuristic must match the declared instance type. 

        """
        arguments = []

        # constructing mandatory arguments:
        arguments.append(self.mqlib_executable)

        if not os.path.isfile(instance_path):
            m = "Error occured while running mqlib interface\n"
            m += f"The following file does not exist:\n{instance_path}"
            raise FileNotFoundError(m)
        

        """
        validating heuristic request (currently we do not mix max-cut instance with qubo heuristics and vise-versa).
        Note that this logic may change in the future since it might be the case that mqlib does not panic while 
        getting cross instance-heuristic couple (it knows how to convert QUBO into max-cut and vice-versa)
        
        """


        if not heuristic_name in self.all_heuristics:
            m = f"Recieved an invalid heuristic name for MQLib: {heuristic_name}"
            raise ValueError(m)


        # if true, we allow running Max-Cut only with Max-Cut heuristics (same for QUBO)
        # false allows mixing between instance-type and heuristic orientation.
        if strict_match:
            if instance_type == "M"  and heuristic_name not in self.max_cut_heuristics:
                m = f"Recieved an invalid heuristic name for Max-Cut instance: {heuristic_name}"
                raise ValueError(m)
            
            elif instance_type == "Q"  and heuristic_name not in self.qubo_heuristics:
                m = f"Recieved an invalid heuristic name for QUBO instance: {heuristic_name}"
                raise ValueError(m)

        arguments.extend(["-h", heuristic_name])


        # filling the matching argument for QUBO/Max-Cut instance:
        instnace_flag:str = self._get_instance_flag(instance_type)
        arguments.extend([instnace_flag, instance_path])


        # optional arguments (we might want to participate the self.state of these parameters in the future)
        if run_time is not None:
            arguments.extend(["-r", str(run_time)])

        if seed is not None:
            arguments.extend(["-s", str(seed)])
        
        
        # Adding the argument to print the solution itself
        arguments.extend(["-ps"])


        # executing with arguments:
        m: str = "Error occured while executing a heuristic via MQLib interface"
        result = self._execute_mqlib_with_args(arguments=arguments, error_msg=m)
        return parse_heuristic_output(result.stdout)
   
    def get_heuristics_namelist(self)->List[str]: # TODO: decide what structure to hold the list
        """
        Retutns an object containing:
        Max-Cut/QUBO heuristics with their descriptions
        """
        arguments = [self.mqlib_executable, "-l"]
        m = "Error: unable to fetch heuristics list from MQLib"
        result = self._execute_mqlib_with_args(arguments=arguments, error_msg=m)
        return parse_heuristics_list(result.stdout)
    
    def get_instance_metrics(self, instance_path:str, instance_type: str)->str: # we'll probably need a dict but it's good for now

        arguments:List[str] = []
        arguments.append(self.mqlib_executable)
        arguments.extend(["-mh", "-m"])

        if not os.path.isfile(instance_path):
            m = "Error occured while running mqlib interface\n"
            m += f"The following instance-file does not exist:\n{instance_path}"
            raise FileNotFoundError(m)

        instance_flage: str = self._get_instance_flag(instance_type)
        arguments.extend([instance_flage, instance_path])

        m = "Error occured while calculating instance metrics"
        result = self._execute_mqlib_with_args(arguments=arguments, error_msg=m)
        return parse_metric_output(result.stdout)

    def recommended_heuristic_name(self, instance_path:str, instance_type: str)->str:
        """
        Given an instance, returns the prediction (name) of the most-recomended
        heuristic - based on the instance's metrics.

        Note:
        We use  the MQLib "-hh" flag - which compulsively runs the predicted-heuristic itself.
        therefore, we use ["-r 0"] in order to shorten the runtime.
        In addition, We parse the returned value in order to return the clean heuristic-name
        """
        arguments = [self.mqlib_executable, "-r", "10", "-hh"]
        instance_flage: str = self._get_instance_flag(instance_type)
        arguments.extend([instance_flage, instance_path])
        
        # running the hyper heuristic:
        m = "Error occured while running hyper-heuristic."
        result = self._execute_mqlib_with_args(arguments=arguments, error_msg=m)
        recomended_h = parse_hyper_heuristic_output(result.stdout)

        m = f"The name {recomended_h} recomended by \'-hh\' does not exist"
        assert recomended_h in self.all_heuristics , m
        return recomended_h
        
    def run_hyper_heuristic(self,
                            instance_path: str,
                            instance_type: str, 
                            run_time: Union[int, None] = None, 
                            seed: Union[int, None] = None
                            )->str:
        """
        Given an instance, this function predics the most recommened heuristic, runs it
        and returns the results (TODO: determine what "results" mean!)
        """
        h_prediction: str = self.recommended_heuristic_name(instance_path, instance_type)
        result = self.run_heuristic(instance_path, instance_type, h_prediction, run_time, seed)
        return result # the result is already parsed at this point

    # private methods for managing inernal logic:
    def _get_instance_flag(self, instance_type: str) -> str:

        m: str = ""
        instance_falg: str = None
        if instance_type == "M":
            instance_falg ="-fM"

        elif instance_type == "Q":
            instance_falg ="-fQ"

        else:
            m += f"Illegal instance type:{instance_type}\n"
            m += f"Expecting \'M\' for max-cut, or \'Q\' for qubo."
            raise ValueError(m)
        
        return instance_falg
    
    def _execute_mqlib_with_args(self, arguments: List[str], error_msg: str="")-> subprocess.CompletedProcess:
        """
        This is a privat method that takes a list of arguments, executes them via subprocess - and returns
        a CompletedProcess objetct.

        The results of the run are present in  'CompletedProcess.stdout/stderr'.
        This method might throw an exception of type: subprocess.CalledProcessError
        
        arguments[0] is assumed to be self.mqlib_executable (always!)
        """
   


        try:
            result = subprocess.run(args=arguments, 
                                    capture_output=True, # do not print results, save them internally 
                                    text=True, # do not save as bytes but as characters
                                    check=True, # throw exception if exit-status is not zero
                                    cwd= self.mqlib_working_dir # important ! this makes mqlib operate under its expected working directory
                                    ) # returns a  'subprocess.CompletedProcess' object
            
            return result
    
        except subprocess.CalledProcessError as e:
            print(error_msg)
            print(f"E stderr:\n{e.stderr}")
            raise




if __name__ == '__main__':

    pass

    