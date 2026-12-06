// Auto-generated. Do not edit.
#include <R.h>
#include <Rmath.h>
#include <R_ext/Boolean.h>
#include <R_ext/Rdynload.h>
#include <Rdefines.h>
#include <Rinternals.h>
#include <R_ext/Complex.h>

#include "convert.h"
#include "convert_elements.h"
#include "Ropendp.h"
#include "opendp.h"
#include "opendp_extras.h"
#include "ownership.h"


static SEXP combinators__amplify_without_replacement_exec(void *data) {
    SEXP input_metric = ((SEXP *)data)[0];
    SEXP output_measure = ((SEXP *)data)[1];
    SEXP privacy_map = ((SEXP *)data)[2];
    SEXP population_size = ((SEXP *)data)[3];
    SEXP sample_size = ((SEXP *)data)[4];
    SEXP T_privacy_map = ((SEXP *)data)[5];
    SEXP log = ((SEXP *)data)[6];
    // Convert arguments to c types.
    PROTECT(input_metric);
    PROTECT(output_measure);
    PROTECT(privacy_map);
    PROTECT(population_size);
    PROTECT(sample_size);
    PROTECT(T_privacy_map);
    PROTECT(log);

    char * c_T_privacy_map = rt_to_string(T_privacy_map);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyMeasure * c_output_measure = sexp_to_anymeasureptr(output_measure);
    CallbackFn c_privacy_map = sexp_to_callbackfn(privacy_map, c_T_privacy_map);
    size_t c_population_size = (size_t)Rf_asInteger(population_size);
    size_t c_sample_size = (size_t)Rf_asInteger(sample_size);

    // Call library function.
    FfiResult_____AnyFunction _result = opendp_combinators__amplify_without_replacement(c_input_metric, c_output_measure, &c_privacy_map, c_population_size, c_sample_size);

    UNPROTECT(7);
    if(_result.tag == Err_____AnyFunction)
        return(extract_error(_result.err));
    AnyFunction* _return_value = _result.ok;
    return(anyfunctionptr_to_sexp(_return_value, log));
}

SEXP combinators__amplify_without_replacement(
    SEXP input_metric, SEXP output_measure, SEXP privacy_map, SEXP population_size, SEXP sample_size, SEXP T_privacy_map, SEXP log
) {
    SEXP args[] = {input_metric, output_measure, privacy_map, population_size, sample_size, T_privacy_map, log};
    return opendp_with_scope(combinators__amplify_without_replacement_exec, args);
}


static SEXP combinators__make_adaptive_composition_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP output_measure = ((SEXP *)data)[2];
    SEXP d_in = ((SEXP *)data)[3];
    SEXP d_mids = ((SEXP *)data)[4];
    SEXP QO = ((SEXP *)data)[5];
    SEXP T_d_in = ((SEXP *)data)[6];
    SEXP T_d_mids = ((SEXP *)data)[7];
    SEXP log = ((SEXP *)data)[8];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(output_measure);
    PROTECT(d_in);
    PROTECT(d_mids);
    PROTECT(QO);
    PROTECT(T_d_in);
    PROTECT(T_d_mids);
    PROTECT(log);

    char * c_QO = rt_to_string(QO);
    char * c_T_d_in = rt_to_string(T_d_in);
    char * c_T_d_mids = rt_to_string(T_d_mids);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyMeasure * c_output_measure = sexp_to_anymeasureptr(output_measure);
    AnyObject * c_d_in = sexp_to_anyobjectptr_temp(d_in, T_d_in);
    AnyObject * c_d_mids = sexp_to_anyobjectptr_temp(d_mids, T_d_mids);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_combinators__make_adaptive_composition(c_input_domain, c_input_metric, c_output_measure, c_d_in, c_d_mids);

    UNPROTECT(9);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP combinators__make_adaptive_composition(
    SEXP input_domain, SEXP input_metric, SEXP output_measure, SEXP d_in, SEXP d_mids, SEXP QO, SEXP T_d_in, SEXP T_d_mids, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, output_measure, d_in, d_mids, QO, T_d_in, T_d_mids, log};
    return opendp_with_scope(combinators__make_adaptive_composition_exec, args);
}


static SEXP combinators__make_approximate_exec(void *data) {
    SEXP measurement = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(measurement);
    PROTECT(log);

    AnyMeasurement * c_measurement = sexp_to_anymeasurementptr(measurement);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_combinators__make_approximate(c_measurement);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP combinators__make_approximate(
    SEXP measurement, SEXP log
) {
    SEXP args[] = {measurement, log};
    return opendp_with_scope(combinators__make_approximate_exec, args);
}


static SEXP combinators__make_chain_mt_exec(void *data) {
    SEXP measurement1 = ((SEXP *)data)[0];
    SEXP transformation0 = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(measurement1);
    PROTECT(transformation0);
    PROTECT(log);

    AnyMeasurement * c_measurement1 = sexp_to_anymeasurementptr(measurement1);
    AnyTransformation * c_transformation0 = sexp_to_anytransformationptr(transformation0);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_combinators__make_chain_mt(c_measurement1, c_transformation0);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP combinators__make_chain_mt(
    SEXP measurement1, SEXP transformation0, SEXP log
) {
    SEXP args[] = {measurement1, transformation0, log};
    return opendp_with_scope(combinators__make_chain_mt_exec, args);
}


static SEXP combinators__make_chain_pm_exec(void *data) {
    SEXP postprocess1 = ((SEXP *)data)[0];
    SEXP measurement0 = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(postprocess1);
    PROTECT(measurement0);
    PROTECT(log);

    AnyFunction * c_postprocess1 = sexp_to_anyfunctionptr(postprocess1);
    AnyMeasurement * c_measurement0 = sexp_to_anymeasurementptr(measurement0);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_combinators__make_chain_pm(c_postprocess1, c_measurement0);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP combinators__make_chain_pm(
    SEXP postprocess1, SEXP measurement0, SEXP log
) {
    SEXP args[] = {postprocess1, measurement0, log};
    return opendp_with_scope(combinators__make_chain_pm_exec, args);
}


static SEXP combinators__make_chain_tt_exec(void *data) {
    SEXP transformation1 = ((SEXP *)data)[0];
    SEXP transformation0 = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(transformation1);
    PROTECT(transformation0);
    PROTECT(log);

    AnyTransformation * c_transformation1 = sexp_to_anytransformationptr(transformation1);
    AnyTransformation * c_transformation0 = sexp_to_anytransformationptr(transformation0);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_combinators__make_chain_tt(c_transformation1, c_transformation0);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP combinators__make_chain_tt(
    SEXP transformation1, SEXP transformation0, SEXP log
) {
    SEXP args[] = {transformation1, transformation0, log};
    return opendp_with_scope(combinators__make_chain_tt_exec, args);
}


static SEXP combinators__make_composition_exec(void *data) {
    SEXP measurements = ((SEXP *)data)[0];
    SEXP T_measurements = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(measurements);
    PROTECT(T_measurements);
    PROTECT(log);

    char * c_T_measurements = rt_to_string(T_measurements);
    AnyObject * c_measurements = sexp_to_anyobjectptr_temp(measurements, T_measurements);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_combinators__make_composition(c_measurements);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP combinators__make_composition(
    SEXP measurements, SEXP T_measurements, SEXP log
) {
    SEXP args[] = {measurements, T_measurements, log};
    return opendp_with_scope(combinators__make_composition_exec, args);
}


static SEXP combinators__make_fix_delta_exec(void *data) {
    SEXP measurement = ((SEXP *)data)[0];
    SEXP delta = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(measurement);
    PROTECT(delta);
    PROTECT(log);

    AnyMeasurement * c_measurement = sexp_to_anymeasurementptr(measurement);
    double c_delta = Rf_asReal(delta);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_combinators__make_fix_delta(c_measurement, c_delta);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP combinators__make_fix_delta(
    SEXP measurement, SEXP delta, SEXP log
) {
    SEXP args[] = {measurement, delta, log};
    return opendp_with_scope(combinators__make_fix_delta_exec, args);
}


static SEXP combinators__make_fixed_approxDP_to_approxDP_exec(void *data) {
    SEXP measurement = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(measurement);
    PROTECT(log);

    AnyMeasurement * c_measurement = sexp_to_anymeasurementptr(measurement);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_combinators__make_fixed_approxDP_to_approxDP(c_measurement);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP combinators__make_fixed_approxDP_to_approxDP(
    SEXP measurement, SEXP log
) {
    SEXP args[] = {measurement, log};
    return opendp_with_scope(combinators__make_fixed_approxDP_to_approxDP_exec, args);
}


static SEXP combinators__make_fully_adaptive_composition_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP output_measure = ((SEXP *)data)[2];
    SEXP d_in = ((SEXP *)data)[3];
    SEXP QI = ((SEXP *)data)[4];
    SEXP T_d_in = ((SEXP *)data)[5];
    SEXP log = ((SEXP *)data)[6];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(output_measure);
    PROTECT(d_in);
    PROTECT(QI);
    PROTECT(T_d_in);
    PROTECT(log);

    char * c_QI = rt_to_string(QI);
    char * c_T_d_in = rt_to_string(T_d_in);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyMeasure * c_output_measure = sexp_to_anymeasureptr(output_measure);
    AnyObject * c_d_in = sexp_to_anyobjectptr_temp(d_in, T_d_in);

    // Call library function.
    FfiResult_____AnyOdometer _result = opendp_combinators__make_fully_adaptive_composition(c_input_domain, c_input_metric, c_output_measure, c_d_in);

    UNPROTECT(7);
    if(_result.tag == Err_____AnyOdometer)
        return(extract_error(_result.err));
    AnyOdometer* _return_value = _result.ok;
    return(anyodometerptr_to_sexp(_return_value, log));
}

SEXP combinators__make_fully_adaptive_composition(
    SEXP input_domain, SEXP input_metric, SEXP output_measure, SEXP d_in, SEXP QI, SEXP T_d_in, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, output_measure, d_in, QI, T_d_in, log};
    return opendp_with_scope(combinators__make_fully_adaptive_composition_exec, args);
}


static SEXP combinators__make_privacy_filter_exec(void *data) {
    SEXP odometer = ((SEXP *)data)[0];
    SEXP d_in = ((SEXP *)data)[1];
    SEXP d_out = ((SEXP *)data)[2];
    SEXP T_d_in = ((SEXP *)data)[3];
    SEXP T_d_out = ((SEXP *)data)[4];
    SEXP log = ((SEXP *)data)[5];
    // Convert arguments to c types.
    PROTECT(odometer);
    PROTECT(d_in);
    PROTECT(d_out);
    PROTECT(T_d_in);
    PROTECT(T_d_out);
    PROTECT(log);

    char * c_T_d_in = rt_to_string(T_d_in);
    char * c_T_d_out = rt_to_string(T_d_out);
    AnyOdometer * c_odometer = sexp_to_anyodometerptr(odometer);
    AnyObject * c_d_in = sexp_to_anyobjectptr_temp(d_in, T_d_in);
    AnyObject * c_d_out = sexp_to_anyobjectptr_temp(d_out, T_d_out);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_combinators__make_privacy_filter(c_odometer, c_d_in, c_d_out);

    UNPROTECT(6);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP combinators__make_privacy_filter(
    SEXP odometer, SEXP d_in, SEXP d_out, SEXP T_d_in, SEXP T_d_out, SEXP log
) {
    SEXP args[] = {odometer, d_in, d_out, T_d_in, T_d_out, log};
    return opendp_with_scope(combinators__make_privacy_filter_exec, args);
}


static SEXP combinators__make_pureDP_to_zCDP_exec(void *data) {
    SEXP measurement = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(measurement);
    PROTECT(log);

    AnyMeasurement * c_measurement = sexp_to_anymeasurementptr(measurement);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_combinators__make_pureDP_to_zCDP(c_measurement);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP combinators__make_pureDP_to_zCDP(
    SEXP measurement, SEXP log
) {
    SEXP args[] = {measurement, log};
    return opendp_with_scope(combinators__make_pureDP_to_zCDP_exec, args);
}


static SEXP combinators__make_select_private_candidate_exec(void *data) {
    SEXP measurement = ((SEXP *)data)[0];
    SEXP stop_probability = ((SEXP *)data)[1];
    SEXP threshold = ((SEXP *)data)[2];
    SEXP log = ((SEXP *)data)[3];
    // Convert arguments to c types.
    PROTECT(measurement);
    PROTECT(stop_probability);
    PROTECT(threshold);
    PROTECT(log);

    AnyMeasurement * c_measurement = sexp_to_anymeasurementptr(measurement);
    double c_stop_probability = Rf_asReal(stop_probability);
    double c_threshold = Rf_asReal(threshold);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_combinators__make_select_private_candidate(c_measurement, c_stop_probability, c_threshold);

    UNPROTECT(4);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP combinators__make_select_private_candidate(
    SEXP measurement, SEXP stop_probability, SEXP threshold, SEXP log
) {
    SEXP args[] = {measurement, stop_probability, threshold, log};
    return opendp_with_scope(combinators__make_select_private_candidate_exec, args);
}


static SEXP combinators__make_zCDP_to_approxDP_exec(void *data) {
    SEXP measurement = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(measurement);
    PROTECT(log);

    AnyMeasurement * c_measurement = sexp_to_anymeasurementptr(measurement);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_combinators__make_zCDP_to_approxDP(c_measurement);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP combinators__make_zCDP_to_approxDP(
    SEXP measurement, SEXP log
) {
    SEXP args[] = {measurement, log};
    return opendp_with_scope(combinators__make_zCDP_to_approxDP_exec, args);
}

